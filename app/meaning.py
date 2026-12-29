"""Ask the agent what a name means, then save the answer through the write door.

  docker compose run --rm app python -m app.meaning Akshay

The agent only fills in NameMeaning. Plain code saves it: the agent has no tools at all.
"""

import sys
import uuid
import warnings

from strands import Agent
from strands.types.exceptions import MCPClientInitializationError, StructuredOutputException

from app.doors import ollama, write_door
from app.settings import AppSettings
from shared.contract import SAVE_NAME, NameMeaning, SavedName

SYSTEM_PROMPT = (
    "You explain what people's first names mean. Give the meaning, and the language or "
    "culture the name comes from if you know it, in one or two short sentences. If you "
    "don't know the name, say so plainly instead of making a meaning up."
)


# When the model answers in plain text instead of filling the schema, Strands asks again and
# tries to force the schema tool. Ollama can't force a tool and prints this warning; Strands
# then accepts the answer if it is one JSON object that fits the schema. Harmless, so hidden.
warnings.filterwarnings("ignore", message="A ToolChoice was provided")


class NotSaved(Exception):
    """The server turned the save down, or couldn't be reached. The message says why."""


def meaning_of(name: str, settings: AppSettings) -> NameMeaning:
    """The agent's answer, as a NameMeaning: Strands makes the model fill in that schema."""
    agent = Agent(model=ollama(settings), system_prompt=SYSTEM_PROMPT, callback_handler=None)
    result = agent(f"The name is: {name}", structured_output_model=NameMeaning)
    # Keep the name exactly as the user typed it; the model supplies everything else.
    # model_validate checks every field again, including the name.
    return NameMeaning.model_validate({**result.structured_output.model_dump(), "name": name})


def save(entry: NameMeaning, settings: AppSettings) -> SavedName:
    """Call save_name through the write door, from code, and return the saved row."""
    try:
        with write_door(settings) as door:
            result = door.call_tool_sync(
                f"save-{uuid.uuid4()}", SAVE_NAME, {"entry": entry.model_dump()}
            )
    except MCPClientInitializationError as error:
        raise NotSaved(f"Can't reach names-db at {settings.names_db_url}.") from error
    if result["status"] != "success":
        raise NotSaved(" ".join(part.get("text", "") for part in result["content"]).strip())
    return SavedName.model_validate(result["structuredContent"])


def main() -> int:
    name = " ".join(sys.argv[1:]).strip() or input("Name: ").strip()
    if not name:
        print("Type a name, for example: python -m app.meaning Akshay")
        return 1
    settings = AppSettings()  # Filled from the environment or .env.

    print(f"Asking {settings.ollama_model} what {name} means...")
    try:
        entry = meaning_of(name, settings)
    except StructuredOutputException:
        print("The model didn't fill in the schema. Try again, or another model. Nothing saved.")
        return 1
    print("The agent filled in:")
    for field, value in entry.model_dump().items():
        print(f"  {field}: {value}")

    try:
        saved = save(entry, settings)
    except NotSaved as reason:
        print(f"Not saved. {reason}")
        return 1
    print(f"Saved as row {saved.id}, at {saved.created_at:%Y-%m-%d %H:%M:%S %Z}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
