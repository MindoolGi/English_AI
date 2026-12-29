#!/bin/bash
# Runs once, when the database volume is empty (INF-09).
#   english_owner: owns the tables, used only by migrations
#   english_app:   reads and writes rows, cannot change tables
#
# The PostgreSQL image sources this file when it is not executable, for example after
# copying it from Windows. The subshell keeps these options out of the image's own script.
(
set -euo pipefail

: "${DB_OWNER_PASSWORD:?}" "${DB_APP_PASSWORD:?}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v db="$POSTGRES_DB" \
  -v owner_password="$DB_OWNER_PASSWORD" \
  -v app_password="$DB_APP_PASSWORD" <<'SQL'
CREATE ROLE english_owner LOGIN PASSWORD :'owner_password';
CREATE ROLE english_app LOGIN PASSWORD :'app_password';

REVOKE ALL ON DATABASE :"db" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"db" TO english_owner, english_app;

GRANT USAGE, CREATE ON SCHEMA public TO english_owner;
GRANT USAGE ON SCHEMA public TO english_app;

ALTER DEFAULT PRIVILEGES FOR ROLE english_owner IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO english_app;
SQL
)
