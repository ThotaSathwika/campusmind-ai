#!/bin/bash
set -eu
cd "$(dirname "$0")"
PY="$PWD/.venv/bin/python"
if [ ! -x "$PY" ]; then PY="$HOME/Downloads/CampusMind-AI/.venv/bin/python"; fi
if [ ! -x "$PY" ]; then PY="$(command -v python3)"; fi
echo "Python $PY"
"$PY" -c 'import pymupdf, numpy, psutil, streamlit, openpyxl' || { echo 'Missing packages. See README for fresh setup.'; exit 1; }
case "${1:-run}" in
 check) "$PY" setup_local.py --check ;;
 run) "$PY" setup_local.py && exec "$PY" -m streamlit run app.py ;;
 evaluate) "$PY" setup_local.py && exec "$PY" -m evaluation.evaluate ;;
 *) echo 'Use bash mac.sh check, run or evaluate'; exit 2 ;;
esac
