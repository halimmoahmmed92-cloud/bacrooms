# Backrooms Mode, the mod: design and plan

Goal: everything version 8 of the datapack does, as a Fabric mod for Minecraft 26.4, plus what a datapack cannot do.
The datapack (folder above) stays as it is, for people who prefer it on 1.21.4.

## Decisions
- Fabric, Minecraft 26.4 and 26.4.1, Java 25. Only Fabric API is required: Steve's animations use the game's own model system, so players have nothing else to install.
- Needed on the server and on every client.
- Same rooms, sounds, stories, distances and timings as version 8, except bodies (about three times rarer) and the hum and crackling of the lamps (more often and a little louder): players asked for it. Text shown to players is in English, in one language file.
- The world data (rooms, loot, level) is converted once from version 8 by `tools/convert_v8.py`. After that, the files in `src/main/resources` are the source and are edited directly.

## What replaces what
| Version 8 | Mod |
|---|---|
| Scoreboards, storage | `HuntState` (saved with the world), `Visitor` (saved with the player) |
| Carrot on a stick, flint | Real items: flashlight with its own charge, battery, chalk, almond water |
| Invisible item frames | Chalk mark block, 8 directions on floors, walls and ceilings |
| Light block and marker | `flashlight_glow` block that removes itself if nobody is holding the light |
| Bell, glass and interaction entity | Beacon block with a real beam |
| Marker that drips | Leaking ceiling block |
| Armor stand and items on the floor | `CorpseEntity` with an inventory window |
| Armor stand Steve | `SteveEntity`: breathes, turns his head, and walks closer while nobody is looking |

## How the level is built
Every step goes on top of the one before, in the order of the game's generation steps:
1. `office`: one plan in every chunk, turned at random. Plans may overlap, which keeps the maze irregular.
2. `rooms`: furnished 16 x 16 rooms, about one chunk in five. They clear their ground first. They stand on every second chunk, so they never touch each other.
3. `halls`: one per 9 x 9 chunks, placed by their centre. The distance between two of them leaves room for the largest.
4. Props, bodies and barrels, then floor patterns and ceiling lights, then darkness, leaks and exits.

Rooms are drawn with blocks of the game (`tools/rooms.py`), then `tools/blocks.py` trades them for the mod's own and writes the rules below. Lights and vents only grow in `ceiling_tile`, stains and worn patches only on `office_carpet`, `ceiling_tile` and `wallpaper`. Darkness puts lamps out but leaves them in place, and skips open air and every `cold_light`.
Every solid block of the mod must be in the tag `minecraft:blocks_motion_no_leaves`: since 26.4 that tag is what "solid" means. Without it the flat generator lays floor and ceiling after the lamps, and the level stays dark.
Rooms with another floor or ceiling therefore keep it.

## Rules that must hold
1. The clues in the journals always match the real beacon positions. Corin's false clue is always the red beacon's wing.
2. A player who dies in the Backrooms loses nothing and duplicates nothing: every item is in the body, once. The body always lies where others can reach it, even after a death inside a wall.
3. Two players searching the same body see the same items.
4. Steve never appears in view of the player he follows.
5. No flashlight light stays behind: after a logout, a crash, or when the item is dropped.
6. The Reception and the beacon rooms never cut a hall (`Halls.mayCover`).
7. Nobody arrives in a closed corner (`Spots.nearWithWayOut`), and nearly the whole level can be reached on foot.
8. A cassette is never lost or copied: it is in the body, in a hand, on the floor or in a computer (`OldComputerBlock.TAPE`).
9. `reset` moves the beacons and turns off the old rooms, even if they are far away at that moment.

## Order of work, each step tested before the next
1. Project, items, blocks, entities registered; converted level generates without errors.
2. Portals, entering, leaving, first kit.
3. Flashlight, battery, chalk.
4. Hunt: positions, rooms, beacons, door, journals.
5. Bodies: explorers, players, inventory window.
6. Steve, then sounds and events.
7. Commands, then a real client with screenshots.

Tests: `gradlew runGameTest` (server, real game rules) and `gradlew runClientGameTest` (real client, screenshots).
