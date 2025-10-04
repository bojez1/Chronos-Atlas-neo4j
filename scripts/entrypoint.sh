#!/bin/bash
# chronos-atlas/scripts/entrypoint.sh

# --- 1. Database Wait Check ---
# The Neo4j driver uses the bolt protocol on port 7687.
# We ping this port to ensure the DB is ready before starting the API.

DB_HOST="db"
DB_PORT="7687"
MAX_RETRIES=60
RETRY_COUNT=0

echo "Waiting for Neo4j database to start at bolt://${DB_HOST}:${DB_PORT}..."

# Loop until a successful connection is established
while ! nc -z ${DB_HOST} ${DB_PORT} && [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
  echo "Neo4j is unavailable - sleeping for 1 second..."
  sleep 1
  RETRY_COUNT=$((RETRY_COUNT + 1))
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
  echo "Error: Neo4j did not become available after $MAX_RETRIES seconds."
  exit 1
fi

echo "Neo4j database is ready! Proceeding with main command."

# --- 2. Main Command Execution ---

# If the command passed to the container is not 'bash', execute it (e.g., 'uvicorn main:app')
if [ "$1" != "bash" ]; then
  exec "$@"
fi

# Otherwise, just run bash (for interactive shell use)
exec /bin/bash