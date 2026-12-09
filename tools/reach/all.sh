#!/usr/bin/env bash
# usage: all.sh <decomp root> <extracted files/data dir> <output dir> [sublevel...]   -- run reach over every course, from its first entrance
set -u; H=$(dirname "$(realpath "$0")"); D=$1 X=$2 O=$3; shift 3; mkdir -p "$O"
[ $# = 0 ] && set -- 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 30 31 32 33 34 35 37 39 42 43 44 46 48 1 2 3 4 5
[ -x "$H/../../build/reach" ] || g++ -O3 -march=native -ffast-math -fopenmp -w "$H/reach.cpp" -o "$H/../../build/reach"
for s; do
    python3 "$H/export.py" "$D" "$X" "$s" --objects > "$O/$s.txt" 2> "$O/$s.name" || { echo "$s: export failed"; continue; }
    timeout 900 "$H/../../build/reach" "$O/$s.txt" > "$O/$s.margin" 2>/dev/null; echo "$s done"
done
