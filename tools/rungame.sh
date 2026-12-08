#!/usr/bin/env bash
# Dev harness: run the isolated game copy for N seconds with NO window.
# usage: rungame.sh SECONDS [ENV=VAL ...]
# Wine's null graphics driver is used and every display socket is hidden, so
# the game cannot reach the desktop even if the driver setting is lost.
set -u
cd "$(dirname "$0")/../run" || exit 1
T=$1; shift
unset DISPLAY WAYLAND_DISPLAY XAUTHORITY
export XDG_RUNTIME_DIR="$PWD/xdg"; mkdir -p -m 700 "$XDG_RUNTIME_DIR"
export WINEPREFIX="$PWD/prefix" WINEDEBUG=-all WINEDLLOVERRIDES="winemenubuilder.exe=d"
W="Z:${PWD//\//\\}"
export SM64DS_ASSET_ROOT="$W" SM64DS_SAVE_PATH="$W\\test.sav" SM64DS_NO_AUDIO=1 SM64DS_NO_PERFLOG=1 SM64DS_INPUT_NOFOCUSGATE=1
timeout 60 wine reg add 'HKCU\Software\Wine\Drivers' /v Graphics /d null /f >/dev/null 2>&1 || { echo "could not select the null driver; not running"; exit 1; }
timeout -k 5 "$T" env "$@" wine walk_window.exe > out.log 2>&1
echo "exit $?"
timeout 10 wineserver -k
