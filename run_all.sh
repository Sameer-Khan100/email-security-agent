#!/usr/bin/env bash
# Rebuild everything: data, traces, all episodes, tables and figures.
# Finished configurations are skipped. Add --force to run them again.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH=src

python -m injection_study build-data
python -m injection_study trace
python -m injection_study run "$@"
python -m injection_study report
