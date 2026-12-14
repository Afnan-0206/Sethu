#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
(
    cd engine
    for preset in release debug sanitize
    do
        cmake --preset "$preset"
        cmake --build --preset "$preset"
        ctest --preset "$preset"
    done
)
.venv/bin/ruff check backend intelligence simulator engine/tests scripts
.venv/bin/ruff format --check backend intelligence simulator engine/tests scripts
.venv/bin/python -m pytest -q backend/tests intelligence simulator/tests
