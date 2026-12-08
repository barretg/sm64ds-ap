# Super Mario 64 DS for Archipelago

- `apworld/sm64ds`: the world, plus the client/launcher (`client.py`)
- `mod/src/ap.cpp`: game mod (32-bit DLL) for the SM64DS PC port's plugin API; `modapi.h` documents that API
- `tools/package.sh`: build the mod and pack `dist/sm64ds.apworld`
- `tools/t.sh`: windowless in-game test against a fake client (needs a game copy in `run/`)
- `tools/extract_placements.py`: dump object placements from the decomp's level data

Player instructions: `apworld/sm64ds/docs/setup_en.md`. Nothing from the game is included.
