"""Ask an agent about the saved names. It reads them through the read door.

  docker compose run --rm app python -m app.ask "Which saved names come from Sanskrit?"

The agent gets the read door's tools, list_names and find_name, and chooses when to call
them. It has no way to save or change a row: those tools aren't behind its door.
"""

import sys

from strands import Agent

from app.doors import ollama, read_door
from app.settings import AppSettings

SYSTEM_PROMPT = (
    "You answer questions about the names saved in a database. Use your tools to look them "
    "up, and answer only from what they return; never guess what is saved. Be brief."
)


def main() -> int:
    question = " ".join(sys.argv[1:]).strip() or input("Question: ").strip()
    if not question:
        print('Ask something, for example: python -m app.ask "Which names are saved?"')
        return 1
    settings = AppSettings()  # Filled from the environment or .env.

    # Strands opens the MCP connection, lists the door's tools for the model, and closes it.
    agent = Agent(
        model=ollama(settings),
        system_prompt=SYSTEM_PROMPT,
        tools=[read_door(settings)],
        callback_handler=None,
    )
    result = agent(question)
    print(str(result).strip())

    calls = {name: tool.call_count for name, tool in result.metrics.tool_metrics.items()}
    print(f"\nTools the agent called: {calls or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
