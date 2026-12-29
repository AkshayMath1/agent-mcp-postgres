"""What the app and the server agree on: the door paths, the tool names and the data shapes.

Both sides import this file, so they can't drift apart.
"""

from datetime import datetime

from pydantic import BaseModel, Field

# The two doors. Each has its own key (see compose.yaml).
WRITE_PATH = "/write/mcp"  # For the app's code: save a name.
READ_PATH = "/read/mcp"  # For agents: read names, never change them.

# The tools behind each door.
SAVE_NAME = "save_name"
LIST_NAMES = "list_names"
FIND_NAME = "find_name"
WRITE_TOOLS = (SAVE_NAME,)
READ_TOOLS = (LIST_NAMES, FIND_NAME)


class NameMeaning(BaseModel):
    """What the agent fills in for one name. The app saves exactly this."""

    name: str = Field(min_length=1, max_length=100, description="The name, as the user typed it.")
    meaning: str = Field(
        min_length=1,
        max_length=500,
        description="What the name means, in one or two short sentences.",
    )
    origin: str | None = Field(
        default=None,
        max_length=100,
        description="The language or culture the name comes from, or None if unknown.",
    )


class SavedName(NameMeaning):
    """One row of the names table, as the server sends it back."""

    id: int
    created_at: datetime


class NameList(BaseModel):
    """Every saved name, oldest first."""

    names: list[SavedName]
