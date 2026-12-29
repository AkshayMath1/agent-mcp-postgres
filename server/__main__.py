"""Start the names-db server: python -m server

Docker Compose runs this in its own container (deploy/names-db/Dockerfile).
"""

import uvicorn
from sqlalchemy import create_engine

from server.server import build_app
from server.settings import ServerSettings


def main() -> None:
    settings = ServerSettings()  # Filled from the environment.
    # The engine keeps a few open connections to Postgres and lends them out (a "pool").
    # pool_pre_ping: test a connection before using it, in case Postgres restarted.
    engine = create_engine(settings.database_url.get_secret_value(), pool_pre_ping=True)
    app = build_app(
        engine, settings.write_key.get_secret_value(), settings.read_key.get_secret_value()
    )
    try:
        # 0.0.0.0 inside the container; Compose publishes the port to this computer only.
        uvicorn.run(app, host="0.0.0.0", port=settings.port)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
