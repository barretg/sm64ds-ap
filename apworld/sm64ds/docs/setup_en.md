# Super Mario 64 DS Setup Guide

## You need
- The [SM64DS PC port](https://tangos.dev/downloads), version 1.1.0 or newer, already set up and working with your own European cartridge dump.
- Archipelago 0.6.4 or newer, and `sm64ds.apworld` (double-click it to install).
- On Linux: Proton or Wine. The client starts the game through the port's own `launch.sh`.

## Playing
1. Open **Super Mario 64 DS Client** from the Archipelago Launcher and connect to your slot.
2. On the **Play** tab, choose your PC port folder (the one with `walk_window.exe`). This is only needed once.
3. Press **Play**, then pick any file.

The client adds an `archipelago` mod to the port's `mods` folder and turns it on (your old settings are kept as
`settings.json.before-archipelago`). The mod does nothing when the game is started normally. Every seed gets its own
save file, so your normal save is never touched. All of the port's options work, including *Stay in course after a star*.
