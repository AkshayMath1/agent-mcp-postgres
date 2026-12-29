"""The database work behind each tool, with SQLAlchemy. Each function is one transaction:
everything in it is saved together, or nothing is."""

from sqlalchemy import Engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db.tables import Name
from shared.contract import NameList, NameMeaning, SavedName


class Refused(Exception):
    """The request was understood and turned down. The message says why."""


def save_name(engine: Engine, entry: NameMeaning) -> SavedName:
    """INSERT one row. A name that is already saved is refused."""
    with Session(engine) as session, session.begin():  # Commits at the end of the block.
        row = Name(name=entry.name, meaning=entry.meaning, origin=entry.origin)
        session.add(row)
        try:
            # Send the INSERT now, so a duplicate name fails here and not at the commit.
            session.flush()
        except IntegrityError as error:
            # The unique rule on names.name said no. Leaving the block rolls everything back.
            raise Refused(f"{entry.name} is already saved.") from error
        return SavedName.model_validate(row, from_attributes=True)


def list_names(engine: Engine) -> NameList:
    """SELECT every row, oldest first."""
    with Session(engine) as session:
        rows = session.scalars(select(Name).order_by(Name.id))
        return NameList(names=[SavedName.model_validate(row, from_attributes=True) for row in rows])


def find_name(engine: Engine, name: str) -> SavedName:
    """SELECT one row by name, ignoring upper and lower case."""
    with Session(engine) as session:
        row = session.scalar(select(Name).where(func.lower(Name.name) == name.strip().lower()))
        if row is None:
            raise Refused(f"{name} isn't saved yet.")
        return SavedName.model_validate(row, from_attributes=True)
