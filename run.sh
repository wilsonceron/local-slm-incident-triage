#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

echo "Running baseline + local SLMs (Ollama models that are unreachable are skipped)..."
python3 src/run_experiment.py
