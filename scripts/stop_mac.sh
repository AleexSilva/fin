#!/usr/bin/env bash
# Stop and remove the FinAlly container (macOS/Linux). Keeps the data volume.
set -euo pipefail

docker rm -f finally >/dev/null 2>&1 || true
echo "FinAlly stopped. Data volume finally-data kept."
