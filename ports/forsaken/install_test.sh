#!/bin/bash
set -eu
cd "$(dirname "$0")/../config"
t=$(mktemp -d "${TMPDIR:-/tmp}/forsaken.XXXXXX")
trap 'rm -rf "$t"' EXIT
${CC:-cc} -O1 -w -o "$t/insttest" tests/insttest.c tr1psx.c -lpthread
plan() {
    "$t/insttest" "$t" forsaken forsaken "$t/tools" "$@" > "$t/plan"
    head -1 "$t/plan"
}
src=$t/install/forsaken-us
mkdir -p "$src/data/levels" "$src/data/textures" "$t/tools" "$t/forsaken"
echo unrelated > "$t/install/other.txt"
echo wrong > "$t/install/Track01.bin"
echo map > "$src/data/levels/mission.dat"
echo texture > "$src/data/textures/sample.bmp"
plan
grep -q 'complete 0,' "$t/plan"
! grep -q ' -> ' "$t/plan" || exit 1
printf '%064d\n' 0 > "$src/forsaken-us.id"
plan install
grep -q 'complete 1,' "$t/plan"
grep -qx map "$t/forsaken/data/levels/mission.dat"
grep -qx texture "$t/forsaken/data/textures/sample.bmp"
test -f "$t/install/other.txt"
test -f "$t/install/Track01.bin"
