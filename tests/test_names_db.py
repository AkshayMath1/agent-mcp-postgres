"""Two example tests of the names-db server, on a real Postgres, through real MCP clients.

The clients talk to the server in-process (no HTTP), so these test the doors, the tools and
the database together.
"""

from mcp import Client

from server.server import build_servers
from shared.contract import FIND_NAME, SAVE_NAME

ENTRY = {"name": "Asha", "meaning": "Hope."}


async def test_a_name_saved_through_the_write_door_can_be_read_through_the_read_door(engine):
    write_server, read_server = build_servers(engine)
    async with Client(write_server) as write, Client(read_server) as read:
        saved = await write.call_tool(SAVE_NAME, {"entry": ENTRY})
        found = await read.call_tool(FIND_NAME, {"name": "asha"})

    assert not saved.is_error
    assert found.structured_content["meaning"] == "Hope."


async def test_the_read_door_has_no_save_tool(engine):
    _, read_server = build_servers(engine)
    async with Client(read_server) as read:
        tools = [tool.name for tool in (await read.list_tools()).tools]
        result = await read.call_tool(SAVE_NAME, {"entry": ENTRY})

    assert SAVE_NAME not in tools
    assert result.is_error
