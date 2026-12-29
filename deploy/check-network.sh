#!/bin/bash
# Checks the rules in specs/08-infra.md (INF-02, NET-01) against the running containers.
# Usage: docker compose up -d --wait app && bash deploy/check-network.sh
set -euo pipefail

failed=0
pass() { echo "ok    $1"; }
fail() { echo "FAIL  $1"; failed=1; }

db=$(docker compose ps -q db)
app=$(docker compose ps -q app)
[[ -n $db && -n $app ]] || { echo "app and db must be running" >&2; exit 2; }

image=$(docker inspect -f '{{.Config.Image}}' "$db")
db_ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$db")
db_network=$(docker inspect -f '{{range $name, $_ := .NetworkSettings.Networks}}{{$name}}{{end}}' "$db")
edge_network=${db_network%_backend}_edge

# Try to reach the database from a new container on the given network.
reach_db() { docker run --rm --network "$1" "$image" pg_isready -q -t 3 -h "$db_ip"; }

ports=$(docker port "$app")
if [[ $ports == "8000/tcp -> 127.0.0.1:8000" ]]; then
  pass "app is published on 127.0.0.1:8000 only"
else
  fail "app is published on: $ports"
fi

if [[ -z $(docker port "$db") ]]; then
  pass "db publishes no ports"
else
  fail "db publishes ports: $(docker port "$db")"
fi

# Without this, a broken check would look like a blocked connection.
if reach_db "$db_network"; then
  pass "db is reachable from the backend network"
else
  fail "db is not reachable from the backend network"
fi

if reach_db "$edge_network"; then
  fail "db is reachable from the edge network"
else
  pass "db is not reachable from the edge network"
fi

# No default route means no way out to the internet.
if docker exec "$db" awk '$2 == "00000000" { found = 1 } END { exit !found }' /proc/net/route; then
  fail "db has a route to the internet"
else
  pass "db has no route to the internet"
fi

exit "$failed"
