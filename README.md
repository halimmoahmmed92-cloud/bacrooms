# Backrooms Mode (Minecraft Java 1.21.4)

A datapack that adds a Backrooms dimension, with an optional sound resource pack. No mods needed.

## Files
- `backrooms_datapack.zip`: upload to the world's `datapacks` folder
- `backrooms_sounds.zip`: each player puts it in `resourcepacks`
- `datapack/`, `resourcepack/`: unzipped sources
- `build.py`: regenerates the sources and zips (needs ffmpeg)
- `test.py`: command syntax and portal count check (needs `pip install mecha`)

## Install
1. Use Vanilla 1.21.4 with "Generate structures" on. Back up the world.
2. Upload the datapack, then stop and start the server.
3. When updating from an older version, leave the Backrooms first and delete `world/dimensions/backrooms`.

## Play
- 10 of every 100 blocks are portals. For fewer: `/scoreboard players set #density br.cfg 1`
- Leave: `/trigger br.leave`, or find a black door frame
- Test: `/execute in backrooms:level0 run tp @s 0 2 0`
- Fog looks best at 4 to 5 chunks render distance

## Status
The first version worked in game. The second version (office layout, sounds, atmosphere) passed syntax and file checks but is not confirmed in game. Open issue: `Unknown dimension 'backrooms:level0'` on Aternos. Check `/datapack list` and the server log.

## Ideas for later
Blackouts, a moved chair, signs with your name, a ringing phone, repeating rooms, a paranoia meter, door knocks.
