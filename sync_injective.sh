#!/usr/bin/env bash
# Copy the Injective developer map into injective/ for publishing. The working copy is the source: edit it there.
set -euo pipefail
cd "$(dirname "$0")"
rsync -a --delete --exclude '.*' --exclude maps/snapshots --exclude __pycache__ "${INJECTIVE:-$HOME/injective}/" injective/
python3 build_reference.py
