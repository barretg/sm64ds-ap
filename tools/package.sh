#!/usr/bin/env bash
# Build the mod and pack dist/sm64ds.apworld
set -euo pipefail
cd "$(dirname "$0")/.."; mod/build.sh; mkdir -p dist apworld/sm64ds/data/plugin
cp mod/pkg/mod.json apworld/sm64ds/data/; cp mod/pkg/plugin/archipelago.dll apworld/sm64ds/data/plugin/
rm -f dist/sm64ds.apworld; (cd apworld && python3 -c "
import zipfile,pathlib
z=zipfile.ZipFile('../dist/sm64ds.apworld','w',zipfile.ZIP_DEFLATED)
[z.write(p) for p in sorted(pathlib.Path('sm64ds').rglob('*')) if p.is_file() and '__pycache__' not in p.parts]")
