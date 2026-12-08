#!/usr/bin/env bash
# usage: t.sh SECONDS "ENV=.. ENV=.." "state=.. state=.."   -- one windowless game run against the fake client
cd "$(dirname "$0")/.."; cp mod/pkg/plugin/archipelago.dll run/mods/archipelago/plugin/
[ -z "${KEEP:-}" ] && rm -f run/test.sav
python3 tools/fakeclient.py 38399 $(($1 + 12)) $3 > run/client.log & P=$!
tools/rungame.sh "$1" SM64DS_AP_PORT=38399 $2; kill $P 2>/dev/null; cat run/client.log | head -40
grep -ahE "mod:arch|plugins\].*(skip|fault)|exception" "run/playlog/$(ls -t run/playlog | grep play_ | head -1)" | cut -c1-160 | head -${LINES_MAX:-45}
