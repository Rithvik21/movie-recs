#!/usr/bin/env bash
set -e
WORKERS=${WORKERS:-$((2 * $(nproc) + 1))}
HOST=${HOST:-0.0.0.0}
PORT=${PORT:-8000}
echo "Starting with $WORKERS workers on $HOST:$PORT"
exec uvicorn app.main:app --host "$HOST" --port "$PORT" --workers "$WORKERS"
