#!/bin/bash
# rd.sh KEY REGEX CONTEXT MAX : shows matching lines of a saved report with digits
cd "$(dirname "$0")"; [ -f "data/reports/$1.pdf" ] || { echo "no $1"; exit; }
echo "=== $1"; ../../.venv/Scripts/python -X utf8 masked.py "$1" "$2" "$3" --open | grep -vE '^--|^[0-9]+ *$' | sed -E 's/ {3,}/   /g' | cut -c1-260 | head -"$4"
