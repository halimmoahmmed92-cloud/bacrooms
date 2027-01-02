# Backrooms Mode: the mod

Fabric mod for Minecraft Java **26.4**. It does everything version 8 of the datapack does, plus what a datapack cannot do.
The datapack stays available at the root of this repository, for Minecraft 1.21.4 servers without mods.

## Install
Every player **and** the server need:
1. [Fabric Loader](https://fabricmc.net/use/) 0.20 or newer, for Minecraft 26.4
2. Fabric API for 26.4, in the `mods` folder
3. [`backrooms_mod_26.4.jar`](../backrooms_mod_26.4.jar), in the `mods` folder (on that page, click "Download raw file")

No resource pack and no world setting is needed: sounds, textures and the level are inside the mod.
Worlds of the 1.21.4 datapack are not converted. Start a new world.
After an update, new rooms and blocks only appear in parts of the Backrooms nobody has visited yet.
The server and every player need the same version of the mod.

## New in 9.0.0-alpha.4
- Some explorers wear a camera. Play its cassette on an old computer.
- Bodies are about three times rarer, so each journal takes longer to find.
- The lamps hum and crackle more often and a little louder, and more of them are faulty.

## What is new compared to the datapack
- **Bodies are real.** Right-click one to open its pockets, like a chest. Two players who search the same body see the same items.
- **Some explorers still wear a camera.** Its red light is on while there is a cassette inside. Take the cassette, put it in any old computer (right-click), and listen to what happened to them. Everybody around hears it. An empty hand takes the cassette out again. There are three recordings.
- **When you die in the Backrooms**, your body stays where you fell, with your own skin and everything you carried. Anybody can search it.
- **Steve is a real creature.** He breathes, turns his head, and walks closer while nobody is looking.
- **Flashlight, battery, chalk and almond water are real items**, with their own creative tab. The flashlight shows its charge as a bar.
- **Seventeen new places.** Five wall layouts, eight furnished rooms (`waiting_room`, `restroom`, `server_room`, `chair_circle`, `living_room`, `open_plan`, `flooded`, `spiral`) and four very large halls (`great_hall`, `archives`, `cafeteria`, `long_corridor`). Operators can find one with `/locate structure backrooms:archives`.
- **Its own blocks and textures.** 24 building blocks, all in the creative tab: yellow wallpaper (plain, torn, damp, with a skirting board or a power outlet), plaster, office carpet (plain, worn, damp), ceiling tiles (plain, old, stained, with a vent), three neon lamps, exit sign, office chair, tables that join, cubicle wall, filing cabinet, server rack, and an old computer you can switch on. The whole level is built with them, and every room wears differently. All textures were drawn for this mod.
- The offices always generate, even with "Generate Structures" off, and the "experimental settings" warning is gone.

## Settings and commands
- `/gamerule backrooms:portal_density 10`: how many of every 100 blocks of Overworld floor drop you into the Backrooms (0 turns the portals off).
- `/backrooms leave`: for everybody, back to where you fell in.
- For operators: `/backrooms enter`, `kit`, `map`, `goto <reception|red|yellow|green|blue>`, `battery`, `journals`, `body`, `portals`, `reset`, and `event <steve|blackout|steps|phone|knock>`.

## State
This is an alpha. Everything was tested in the real game with simulated players. Real players have also played it together through Essential. Not tested yet: a real hosted server, and a full hunt from the first body to the last beacon between real players.

The portals work in every world you open with the mod. In a world you want to keep safe, run `/gamerule backrooms:portal_density 0` before walking around.

## Not done yet
- The door behind the Reception desk leads to a placeholder. The next level goes in `Visits.nextLevel`.

## Build
Java 25, then `./gradlew build`. The jar is in `build/libs`.

- `./gradlew runGameTest` plays a whole visit with two simulated players: portals, clues, beacons, journals, Steve, death and a new hunt.
- `./gradlew runClientGameTest` takes pictures in a hidden client, one of every new room included.

| Script (run from this folder) | What it writes |
|---|---|
| `python tools/convert_v8.py` | rooms, loot, journals and sounds, from the version 8 datapack |
| `python tools/rooms.py` | the new rooms and halls, and where they go in the level (after `convert_v8.py`) |
| `python tools/blocks.py` | trades the blocks of the game for the mod's own, adds wear, tags and drops (always last, after `rooms.py`) |
| `python tools/art.py` | textures of the items, beacons and Steve |
| `python tools/block_art.py` | textures of the building blocks |
| `python tools/tapes.py` | the three recordings, made entirely by this script (needs numpy, scipy and soundfile) |
| `python tools/models.py` | models, block states and every text of the game |
