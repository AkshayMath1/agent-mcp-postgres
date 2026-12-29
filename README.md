# mcp-postgres-two-doors

A small, complete example of **agents reaching Postgres only through an MCP server, with access
control at every layer**. You type a name, an agent says what it means, code saves it, and a
second agent answers questions about the saved names.

```
 you ──► app container ─────────────────────────────► names-db container ──► postgres container
         │ meaning agent (fills a Pydantic schema)     │ MCP server            │ table: names
         │ code saves ──── WRITE door + write key ───► │ save_name             │ login: names_app
         │ reader agent ── READ door + read key ─────► │ list_names, find_name │  (read + add only)
         │                                             │                       │
         └─ Ollama on your computer (qwen3.5:4b)       names-db-migrate ─────► creates the tables
                                                       (Alembic, then exits)   as names_owner
```

## What it shows

| Layer | The control |
|---|---|
| **MCP doors** | Two endpoints, each with its own bearer key. The read door has no write tool at all, so no prompt can make an agent save or change anything. |
| **Tools, not SQL** | The server offers three named tools. There is no "run any SQL" tool. |
| **Schema** | Pydantic models in `shared/contract.py`, imported by both sides. Bad input is turned away before it reaches the database. |
| **Database login** | The server logs in as `names_app`, which may only `SELECT` and `INSERT`. Only the migrations use the owner login. |
| **Network** | Postgres is reachable from other containers by name; ports are published to `127.0.0.1` only. |
| **Schema changes** | Alembic migrations, run by a one-shot container before the server starts. |

## Run it

Needs Docker Desktop and [Ollama](https://ollama.com) with `ollama pull qwen3.5:4b`.

```bash
cp .env.example .env        # then put a random value in each line
docker compose up -d --build --wait
docker compose run --rm app python -m app.meaning Priya
docker compose run --rm app python -m app.ask "Which names are saved?"
docker compose run --rm --build names-db-tests
```

## Files

| Path | What it is |
|---|---|
| `shared/contract.py` | The agreement: door paths, tool names, Pydantic shapes |
| `db/tables.py` | The table, as a SQLAlchemy class |
| `db/migrations/` | Alembic: `env.py` and one file per schema change |
| `server/` | The MCP server: the doors and keys (`server.py`), the SQL work (`records.py`) |
| `app/` | The meaning agent and the code that saves (`meaning.py`), the reader agent (`ask.py`) |
| `deploy/` | Dockerfiles, and the script that creates the server's login on Postgres's first start |
| `tests/` | Two example tests against a fresh `names_test` database, run in Docker |
| `compose.yaml` | The five services: `postgres`, `names-db-migrate`, `names-db`, `names-db-tests`, `app` |

## Stack

Python 3.11 · Strands Agents · Ollama · MCP Python SDK · Starlette · SQLAlchemy 2 · Alembic ·
psycopg 3 · Postgres 18 · Docker Compose · pytest · uv
