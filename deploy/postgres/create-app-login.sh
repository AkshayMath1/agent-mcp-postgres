#!/bin/sh
# Runs once, when Postgres starts with an empty data volume.
# Creates the login the names-db server uses. The migration then grants it read and add on
# the names table only, so the server can't change or drop anything even if it is fooled.
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v app_password="$NAMES_APP_PASSWORD" <<'SQL'
CREATE ROLE names_app LOGIN PASSWORD :'app_password';
SQL
