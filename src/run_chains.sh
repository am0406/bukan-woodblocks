#!/bin/bash
# needs sample/{gyoku,chin,large}.txt: book IDs in date order, space separated (see results/books.csv)
ROOT="${BUKAN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"; cd "$ROOT"
for t in gyoku:4 chin:4 large:5; do n=${t%:*}; python -I src/chains.py ${t#*:} $n $(cat sample/$n.txt); done
