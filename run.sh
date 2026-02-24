#!/usr/bin/env bash
set -euo pipefail

# Activate environment (adjust if you use a different name)
if [ -n "${CONDA_PREFIX-}" ]; then
  echo "Using current conda environment"
else
  echo "If not already active, run: conda activate dsci_532_dashboard"
fi

python -m shiny run src/app.py --reload
