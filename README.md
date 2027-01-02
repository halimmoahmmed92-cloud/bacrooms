# Backrooms Mode

By Mohammed Halim.

You slip through the floor of the Overworld into an endless office. Find the four beacons, and do not look behind you.

There are two versions. They do not share worlds, so pick one:

| | Mod (main version) | Datapack |
|---|---|---|
| Minecraft Java | 26.4, with Fabric | 1.21.4, no mods needed |
| Who installs it | the server **and** every player | the server; players only take the sound pack |
| Download | [`backrooms_mod_26.4.jar`](backrooms_mod_26.4.jar) | [`backrooms_datapack.zip`](backrooms_datapack.zip) and [`ressources.zip`](ressources.zip) |
| State | 9.0.0-alpha.4, still growing | version 8, finished |
| Instructions | [mod/README.md](mod/README.md) | below |

The mod does everything the datapack does, and adds its own blocks and textures, seventeen more places, bodies you can open like a chest, cassettes to play on old computers, and Steve as a real creature.

# The datapack (Minecraft Java 1.21.4)

A horror datapack adding a Backrooms dimension, plus a resource pack for sounds and items. No mods needed.

## Features
Hidden portals, office-like level with dark zones, personal Steve stalker with glowing eyes, flashlight and batteries, rare loot barrels, footsteps, knocks, blackouts, ringing phone, skulls and warning signs.

New in version 8:
- **Dead explorers** next to the skulls. Right-click one: its belongings and its journal fall at its feet.
- **Eight journals**, one per explorer. Later bodies sometimes carry a torn copy, so a lost journal is never the end.
- **Four beacons** to find and light. Progress is shared by the whole server.
- **Steve** comes closer and more often with each beacon.
- **Flashlight**: right-click on, right-click off. Flashlights from older versions are replaced by themselves.
- **Chalk**: use it on a floor, wall or ceiling to leave an arrow. Right-click the arrow to turn it, hit it to rub it out.
- **Your own body**: die in the Backrooms and a body with your head holds everything you dropped. Right-click it to get it back. Experience still drops as usual.

## Install
1. Vanilla 1.21.4 with "Generate structures" on. Back up the world.
2. Upload `backrooms_datapack.zip` to `world/datapacks`, then stop and start the server.
3. Each player enables `ressources.zip`, or the server offers it: put this link in the resource pack option, `https://raw.githubusercontent.com/halimmoahmmed92-cloud/bacrooms/main/ressources.zip`

## Update from version 7 or older
1. Everybody leaves the Backrooms (`/trigger br.leave`). Stop the server and back up the world.
2. In `world/datapacks`, delete the old Backrooms zip, then upload the new one. Never keep both.
3. Recommended: delete the folder `world/dimensions/backrooms`. Rooms that already exist keep their old barrels and have no explorers; only new rooms are different. This also deletes everything players built or left in the Backrooms. The beacons and the Reception appear either way.
4. Update the resource pack. Start the server. The chat says `[Backrooms v8] datapack loaded`.

## Commands
- Enter: `/execute in backrooms:level0 run tp @s 0 2 0`
- Leave: `/trigger br.leave`
- Flashlight, battery and chalk: `/function backrooms:kit`
- Fewer portals: `/scoreboard players set #density br.cfg 1`
- Start the beacon hunt again, somewhere else: `/function backrooms:escape/reset`

Tests (operators):
- `/function backrooms:debug/map` shows where the beacons are (spoiler)
- `/function backrooms:debug/goto_reception`, also `goto_red`, `goto_yellow`, `goto_green`, `goto_blue`
- `/function backrooms:debug/battery` gives four batteries: right-click a beacon with one in your inventory
- `/function backrooms:debug/body` puts a dead explorer in front of you, `/function backrooms:debug/journals` drops all eight journals
- `/function backrooms:debug/stalker`, also `footsteps`, `knock`, `blackout`, `phone`
- `/scoreboard players set #lit br.cfg 4` makes Steve as bold as with four beacons (set it back afterwards)
- Player bodies: `/kill @s` inside the Backrooms, then come back

## How the escape works (spoiler)
The first player to enter decides the centre of the hunt: the Reception is 4 to 6 chunks away from them in each direction. Each beacon is in a different wing, 80 to 128 blocks from the Reception bell and then 32 to 64 blocks to one side. The places are random on every server, and the game writes the real ones into the journals. One journal is wrong on purpose, and the notes at the top of `journals.py` say how players can tell.

The door behind the Reception desk leads to a placeholder. The next level goes in `backrooms:next_level/enter` (in the v8 part of `build.py`).

## Building
This is about the datapack; the mod has its own instructions in [mod/README.md](mod/README.md). `python build.py` needs Python and Pillow. It deletes and rewrites `datapack` and `resourcepack`. With ffmpeg, and a `table.mp3` (the stalker's sound, not included) next to it, it makes the sounds again; without them it keeps the sounds that are already there. The stories are in `journals.py`. `python test.py` checks the journals, loot tables and portals, and the command syntax too if `mecha` is installed.

## Status
Version 8 was run in the real game (1.21.4, vanilla data, with simulated players and a real client for screenshots).

Confirmed in game:
- The flashlight turns on and off, lights the spot you look at, and takes its batteries. Before version 8, batteries and flashlights found in barrels were not recognised; those old items now work too.
- Steve's eyes sit on his eyes. They were too high and too close together before.
- Barrels: about 1 per 35 chunks. Version 7 had about 3 in every 2 chunks.
- The clues match the real beacon positions in 40 random draws out of 40.
- Dead players' items: none lost, none copied, also with a full inventory, `keepInventory`, an instant respawn, or two players on one block.
- A version 7 world updates without losing anything.

Not tested yet:
- A full game with several real players, and a real hosted server.
- How scary or how hard it feels: Steve's distances and timings, and how long the hunt takes.

Good to know:
- A datapack cannot open an inventory window on a body. That is why the belongings fall on the floor.
- If two players die at the same instant within 5 blocks of each other, one body holds the items of both.
- Anybody can search a dead player's body, not only its owner.
