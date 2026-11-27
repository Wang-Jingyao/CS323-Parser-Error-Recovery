#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/build.sh > results/build.log 2>&1
python3 scripts/run.py
python3 scripts/analyze.py
