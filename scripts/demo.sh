#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -x engine/build/release/sethu-engine || ! -f frontend/dist/index.html || ! -x .venv/bin/python ]]; then
    echo 'Build the engine, Python environment and browser bundle first. See README.md.'
    exit 1
fi
export OPENBLAS_NUM_THREADS=1
exec .venv/bin/python -m backend serve --demo
