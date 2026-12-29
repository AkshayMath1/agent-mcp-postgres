"""The names-db MCP server: the only program that talks to Postgres.

Two doors, each with its own key:
  /write/mcp  the app's code: save_name
  /read/mcp   agents: list_names and find_name, read-only
A write tool doesn't exist behind the read door, so no prompt can get an agent to call it.
There is no "run any SQL" tool: the tools are the only things anyone can do.
"""

import hmac
from collections.abc import AsyncIterator, Callable
from contextlib import AsyncExitStack, asynccontextmanager
from typing import TypeVar

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from sqlalchemy import Engine
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
from starlette.types import ASGIApp, Receive, Scope, Send

from server import records
from shared.contract import READ_PATH, WRITE_PATH, NameList, NameMeaning, SavedName

T = TypeVar("T")

# Who may call: this computer (the app on your laptop, curl) and other containers by name.
ALLOWED_HOSTS = ["127.0.0.1:*", "localhost:*", "names-db:*"]


def _run(action: Callable[[], T]) -> T:
    """Run a records function. A refusal becomes a tool error with the reason in it."""
    try:
        return action()
    except records.Refused as refusal:
        raise ToolError(str(refusal)) from refusal


def build_servers(engine: Engine) -> tuple[MCPServer, MCPServer]:
    """The write door's server and the read door's server, over the same database."""
    write = MCPServer("names-db (write door)", log_level="WARNING")
    read = MCPServer("names-db (read door)", log_level="WARNING")

    @write.tool()
    def save_name(entry: NameMeaning) -> SavedName:
        """Save a name and its meaning. A name that is already saved is refused."""
        return _run(lambda: records.save_name(engine, entry))

    @read.tool()
    def list_names() -> NameList:
        """Every saved name with its meaning, oldest first. Read-only."""
        return _run(lambda: records.list_names(engine))

    @read.tool()
    def find_name(name: str) -> SavedName:
        """One saved name and its meaning; upper or lower case doesn't matter. Read-only."""
        return _run(lambda: records.find_name(engine, name))

    return write, read


class RequireKey:
    """Lets a request through only if it carries this door's key, as a bearer token."""

    def __init__(self, app: ASGIApp, key: str) -> None:
        if not key:
            raise ValueError("A door's key can't be empty.")
        self.app = app
        self.expected = f"Bearer {key}".encode()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            sent = dict(scope["headers"]).get(b"authorization", b"")
            # compare_digest takes the same time wherever the first wrong letter is, so the
            # time of the answer gives nothing away about the key.
            if not hmac.compare_digest(sent, self.expected):
                await JSONResponse({"error": "missing or wrong key"}, status_code=401)(
                    scope, receive, send
                )
                return
        await self.app(scope, receive, send)


def build_app(engine: Engine, write_key: str, read_key: str) -> Starlette:
    """Both doors in one web app, plus /health for Docker."""
    write, read = build_servers(engine)
    security = TransportSecuritySettings(
        allowed_hosts=ALLOWED_HOSTS,
        allowed_origins=[f"http://{host}" for host in ALLOWED_HOSTS],
    )
    write_app = write.streamable_http_app(transport_security=security)
    read_app = read.streamable_http_app(transport_security=security)

    @asynccontextmanager
    async def lifespan(_: Starlette) -> AsyncIterator[None]:
        # Starlette doesn't start a mounted app's own start-up code, so start both here.
        async with AsyncExitStack() as stack:
            for server in (write, read):
                await stack.enter_async_context(server.session_manager.run())
            yield

    async def health(_: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    # Each MCP app answers at /mcp, so mount it at the path without that ending: /write, /read.
    prefix = "/mcp"
    return Starlette(
        routes=[
            Route("/health", health),
            Mount(WRITE_PATH.removesuffix(prefix), RequireKey(write_app, write_key)),
            Mount(READ_PATH.removesuffix(prefix), RequireKey(read_app, read_key)),
        ],
        lifespan=lifespan,
    )
