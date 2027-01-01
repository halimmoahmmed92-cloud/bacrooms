# Backrooms Mode (Minecraft Java 1.21.4)

By Mohammed Halim.

A horror datapack adding a Backrooms dimension, plus a resource pack for sounds and items. No mods needed.

## Features
Hidden portals, office-like level with dark zones, personal Steve stalker with glowing eyes, flashlight and batteries, loot barrels, footsteps, knocks, blackouts, ringing phone, skulls and warning signs.

## Install
1. Vanilla 1.21.4 with "Generate structures" on. Back up the world.
2. Upload `backrooms_datapack.zip` to `world/datapacks`, then stop and start the server.
3. When updating, delete `world/dimensions/backrooms` if the world generation changed.
4. Each player enables `resourcepack/backrooms_sounds.zip` as a resource pack.

## Commands
- Enter: `/execute in backrooms:level0 run tp @s 0 2 0`
- Leave: `/trigger br.leave`
- Flashlight: `/function backrooms:kit`
- Tests: `/function backrooms:debug/stalker` (also footsteps, knock, blackout, phone)
- Fewer portals: `/scoreboard players set #density br.cfg 1`

## Building
`python build.py` needs ffmpeg, Pillow and a `table.mp3` (the stalker's sound, not included). `python test.py` needs `mecha`.

## Status
Version 7. Syntax and file checks pass. Steve's eye position and the flashlight are not yet confirmed in game.
