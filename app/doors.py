"""The app's two MCP connections to names-db: one per door, each with its own key.

The app never talks to Postgres. It only knows the server's address and a key.
"""

from strands.models.ollama import OllamaModel
from strands.tools.mcp import MCPClient

from app.settings import AppSettings
from shared.contract import READ_PATH, WRITE_PATH


def write_door(settings: AppSettings) -> MCPClient:
    """For the app's code: save_name. Open it with `with write_door(settings) as door:`."""
    return MCPClient(
        url=f"{settings.names_db_url}{WRITE_PATH}",
        headers={"Authorization": f"Bearer {settings.write_key.get_secret_value()}"},
        application_name="two-doors app",
    )


def read_door(settings: AppSettings) -> MCPClient:
    """For agents: list_names and find_name. Give it to Agent(tools=[...])."""
    return MCPClient(
        url=f"{settings.names_db_url}{READ_PATH}",
        headers={"Authorization": f"Bearer {settings.read_key.get_secret_value()}"},
        application_name="two-doors reader agent",
    )


def ollama(settings: AppSettings) -> OllamaModel:
    """The model both agents use, running in Ollama on your laptop.

    think=False: qwen3.5 thinks before it answers unless told not to. For these short tasks
    that took 3 to 16 seconds a name instead of 2 to 3, and Strands drops the thinking anyway.
    """
    return OllamaModel(
        host=settings.ollama_host,
        model_id=settings.ollama_model,
        additional_args={"think": False},
    )
