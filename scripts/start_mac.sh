#!/usr/bin/env bash
# Start the FinAlly container (macOS/Linux). Idempotent.
# Usage: scripts/start_mac.sh [--build] [--open]
set -euo pipefail

IMAGE=finally
CONTAINER=finally
VOLUME=finally-data
URL=http://localhost:8000

cd "$(dirname "$0")/.."

build=false
open_browser=false
for arg in "$@"; do
  case "$arg" in
    --build) build=true ;;
    --open) open_browser=true ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example; set OPENROUTER_API_KEY in it."
fi

if $build || ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  docker build -t "$IMAGE" .
fi

if [ -n "$(docker ps -q -f "name=^${CONTAINER}$")" ] && ! $build; then
  echo "Already running."
else
  docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
  docker run -d --name "$CONTAINER" -p 8000:8000 \
    -v "$VOLUME":/app/db --env-file .env "$IMAGE" >/dev/null
fi

echo "FinAlly is running at $URL"
if $open_browser; then
  (open "$URL" || xdg-open "$URL") >/dev/null 2>&1 || true
fi
