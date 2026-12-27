#!/bin/bash
ROOT="${BUKAN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"; mkdir -p "$ROOT/sample/raw"
# fetch.sh start end id... : half-size single pages from the IIIF server, one at a time, 2 s pause, resumable, stops on repeated failure
a=$1; b=$2; shift 2; bad=0
for id in "$@"; do for n in $(seq $a $b); do f=$(printf %05d $n); o=$ROOT/sample/raw/${id}_$f.jpg; [ -s $o ] && continue
c=$(curl -sS -m 60 -o $o.part -w '%{http_code}' https://codh.rois.ac.jp/pmjt/iiif/$id/${id}_$f.tif/full/2808,/0/default.jpg)
if [ "$c" = 200 ]; then mv $o.part $o; bad=0; else echo "FAIL $id $f $c"; rm -f $o.part; bad=$((bad+1)); [ $bad -ge 5 ] && { echo STOP; exit 1; }; sleep 15; fi
sleep 2; done; echo "$id done $(date +%T)"; done
