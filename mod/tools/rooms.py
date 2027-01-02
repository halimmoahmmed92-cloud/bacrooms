"""Draws the rooms that are new in the mod and puts them in the level, next to the eight plans of version 8.

Run from the mod folder, after convert_v8:  python -B tools/rooms.py
Three kinds:
  LAYOUTS  only walls. They join the version 8 plans and may overlap their neighbours, which keeps the maze irregular.
  ROOMS    furnished, 16 x 16. They clear their own ground first, so nothing cuts through the furniture. About one chunk in five.
  HALLS    very large, one per 9 x 9 chunks. Hunt.java keeps the Reception and the beacons out of them.
In a cell (x, y, z), y = 0 is the floor, 1 to 4 the air of an ordinary room, 5 its ceiling and 6 the bedrock above.
"""
import json, math, os, random, sys
sys.path[:0] = ['tools']
import nbt

DATA = 'src/main/resources/data/backrooms'
DATA_VERSION = 5141   # Minecraft 26.4.1
BYTE, INT, DOUBLE, STR, LIST, COMPOUND, INTS = 1, 3, 6, 8, 9, 10, 11
R = range
WALL, BASE, COLUMN, CEILING = 'stripped_bamboo_block', 'cut_sandstone', 'smooth_sandstone', 'mushroom_stem'
# The ceiling lights only grow in mushroom stem. This one looks almost the same and stays dark.
DARK = 'brown_mushroom_block[down=false,up=false,north=false,south=false,east=false,west=false]'
# These lamps and ceilings are left alone by the darkness that puts out whole blocks of offices.
SPOTLIGHT, LASTING = 'pearlescent_froglight', ('air', 'pearlescent_froglight', 'sea_lantern', 'white_concrete', 'black_concrete')
LIGHT, TABLE = 'ochre_froglight', 'spruce_trapdoor[half=top,open=false]'
OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}

# ---------- drawing ----------
def fill(c, xs, ys, zs, block):
    for x in xs:
        for y in ys:
            for z in zs: c[x, y, z] = block
def wall(c, xs, zs, top=4, block=WALL):
    for x in xs:
        for z in zs:
            for y in R(1, top + 1): c[x, y, z] = BASE if y == 1 and block == WALL else block
def ring(c, a, b, top=4, block=WALL):
    wall(c, R(a, b + 1), (a, b), top, block); wall(c, (a, b), R(a, b + 1), top, block)
def opening(c, xs, zs, height=3): fill(c, xs, R(1, height + 1), zs, 'air')
def chair(c, x, z, looks, wood='oak'): c[x, 1, z] = f'{wood}_stairs[facing={OPPOSITE[looks]},half=bottom]'
def door(c, x, z, facing, wood, is_open):
    for y, half in ((1, 'lower'), (2, 'upper')): c[x, y, z] = f'{wood}_door[half={half},facing={facing},hinge=left,open={str(is_open).lower()}]'
def sign(c, x, y, z, facing, *lines, wood='dark_oak', colour='black', glows=False):
    lines = ([''] + list(lines) if len(lines) < 3 else list(lines)) + [''] * 4
    def side(text, glow): return (COMPOUND, {'messages': (LIST, (STR, text)), 'color': (STR, colour), 'has_glowing_text': (BYTE, int(glow))})
    c[x, y, z] = (f'{wood}_wall_sign[facing={facing}]', {'id': (STR, 'minecraft:sign'), 'front_text': side(lines[:4], glows), 'back_text': side([''] * 4, False), 'is_waxed': (BYTE, 1)})
def painting(x, y, z, facing, variant):
    return {'pos': (LIST, (DOUBLE, [x + .5, y + .5, z + .5])), 'blockPos': (LIST, (INT, [x, y, z])), 'nbt': (COMPOUND, {
        'id': (STR, 'minecraft:painting'), 'variant': (STR, 'minecraft:' + variant), 'facing': (BYTE, {'south': 0, 'west': 1, 'north': 2, 'east': 3}[facing]), 'block_pos': (INTS, [x, y, z])})}

def save(name, c, size, entities=()):
    palette, blocks = [], []
    for (x, y, z), block in sorted(c.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
        assert 0 <= x < size[0] and 0 <= y < size[1] and 0 <= z < size[2], (name, x, y, z)
        block, data = block if isinstance(block, tuple) else (block, None)
        if block not in palette: palette.append(block)
        entry = {'pos': (LIST, (INT, [x, y, z])), 'state': (INT, palette.index(block))}
        if data: entry['nbt'] = (COMPOUND, data)
        blocks.append(entry)
    def state(text):
        block, _, props = text.rstrip(']').partition('[')
        s = {'id': (STR, block if ':' in block else 'minecraft:' + block)}
        if props: s['properties'] = (COMPOUND, {k: (STR, v) for k, v in (p.split('=') for p in props.split(','))})
        return s
    nbt.save(f'{DATA}/structure/{name}.nbt', {'DataVersion': (INT, DATA_VERSION), 'size': (LIST, (INT, list(size))), 'palette': (LIST, (COMPOUND, [state(p) for p in palette])),
        'blocks': (LIST, (COMPOUND, blocks)), 'entities': (LIST, (COMPOUND if entities else 0, list(entities)))})

# ---------- layouts: walls only ----------
LAYOUTS = {}
def layout(name, weight, c): LAYOUTS[name] = weight; save(name, {(x, y - 1, z): b for (x, y, z), b in c.items()}, (16, 4, 16))

c = {}; wall(c, R(0, 12), [3]); wall(c, R(4, 16), [7]); wall(c, R(0, 12), [11])
layout('zigzag', 22, c)
c = {}; wall(c, R(1, 15), [11]); wall(c, (1, 5, 9, 13), R(7, 11)); chair(c, 7, 10, 'north')   # three niches; in one, a chair turned to the wall
chair(c, 7, 9, 'south'); c[3, 4, 10] = 'cobweb'
layout('alcoves', 20, c)
c = {}
for i, x in enumerate(R(1, 15, 3)):
    for j, z in enumerate(R(1, 15, 3)):
        if (i, j) not in ((1, 3), (3, 1), (4, 4)): wall(c, [x], [z], block=COLUMN)
layout('pillar_forest', 18, c)
c = {}; wall(c, (4, 11), R(1, 15)); fill(c, R(5, 11), (3, 4), R(1, 15), CEILING)   # the ceiling comes down to two blocks
layout('low_passage', 20, c)
c = {}
for i in R(16):
    if i not in (7, 8): wall(c, [i], [i]); wall(c, [min(i + 1, 15)], [i])
layout('diagonal', 20, c)

# ---------- rooms: furnished ----------
ROOMS = {}
def room(name, weight, c, entities=()): ROOMS[name] = weight; save(name, c, (16, 6, 16), entities)
def ground(): c = {}; fill(c, R(16), R(1, 5), R(16), 'air'); return c
def lined(block, floor, ceiling):   # offices outside, something else inside: the inner room goes from 3 to 12
    c = ground(); ring(c, 1, 14); ring(c, 2, 13, block=block)
    fill(c, R(2, 14), [0], R(2, 14), floor); fill(c, R(3, 13), [5], R(3, 13), ceiling)
    return c

# every seat looks at a counter where nobody works, except one
c = ground(); ring(c, 1, 14); opening(c, (7, 8), [14]); opening(c, [1], (10, 11))
wall(c, R(2, 14), [3]); fill(c, R(5, 11), [1], [3], 'dark_oak_planks'); fill(c, R(5, 11), [2], [3], 'air')
for z in (6, 8, 10):
    for x in (3, 4, 5, 6, 9, 10, 11, 12): chair(c, x, z, 'north')
chair(c, 10, 8, 'south'); sign(c, 7, 3, 4, 'south', 'NOW SERVING', '4'); sign(c, 8, 3, 4, 'south', 'YOUR NUMBER', '4')
c[2, 1, 13] = 'potted_dead_bush'; c[13, 4, 13] = 'cobweb'
room('waiting_room', 14, c)

# white tiles, cold light
c = lined('quartz_bricks', 'quartz_bricks', 'white_concrete'); c[7, 5, 8] = 'sea_lantern'
door(c, 7, 14, 'north', 'birch', True); opening(c, [7], [13])
wall(c, (4, 6, 8, 10, 12), R(3, 6), 3, 'light_gray_concrete')
for x, is_open in ((3, False), (5, True), (7, False), (9, True), (11, False)):
    c[x, 1, 3] = 'quartz_stairs[facing=north,half=bottom]'; door(c, x, 5, 'north', 'birch', is_open); c[x, 3, 5] = 'light_gray_concrete'
c[11, 1, 6] = c[11, 1, 7] = c[10, 1, 8] = 'redstone_wire'
for z in (8, 9, 10, 11): c[3, 1, z] = 'cauldron'
sign(c, 3, 3, 9, 'east', 'MIRRORS', 'REMOVED FOR', 'YOUR OWN', 'SAFETY', wood='birch')
room('restroom', 12, c)

# machines that still run, for nobody
rng = random.Random(8)
c = lined('gray_concrete', 'polished_deepslate', 'black_concrete'); door(c, 7, 14, 'north', 'spruce', True); opening(c, [7], [13])
for z in (4, 7, 10):
    back = 'south' if z == 4 else 'north'
    for x in R(4, 12):
        if z == 7 and x in (7, 8): continue
        for y in (1, 2, 3): c[x, y, z] = rng.choice(['black_concrete', 'black_concrete', f'observer[facing={OPPOSITE[back]},powered=true]', f'observer[facing={OPPOSITE[back]},powered=false]'])
    c[rng.randrange(4, 7), 2, z] = c[rng.randrange(9, 12), 3, z] = 'waxed_oxidized_copper_bulb[lit=true,powered=true]'
sign(c, 8, 2, 12, 'north', 'DO NOT', 'SWITCH OFF')
room('server_room', 10, c)

# twelve chairs, one of them in the light; one place in the circle is free
c = ground(); ring(c, 1, 14); opening(c, (7, 8), [14]); fill(c, R(2, 14), [5], R(2, 14), DARK); c[8, 5, 8] = SPOTLIGHT
for i in (6, 8, 10):
    chair(c, i, 4, 'south'); chair(c, 4, i, 'east'); chair(c, 12, i, 'west')
chair(c, 6, 12, 'north'); chair(c, 10, 12, 'north'); chair(c, 8, 8, 'south')
room('chair_circle', 7, c)

# somebody tried to remember a home; the daylight in the window is a lamp
c = ground(); ring(c, 1, 14); fill(c, R(2, 14), R(1, 5), [2], WALL); ring(c, 2, 13, block='white_terracotta'); wall(c, R(3, 13), [3], block='white_terracotta')
fill(c, R(2, 14), [0], R(2, 14), 'oak_planks'); fill(c, R(3, 13), [5], R(4, 13), 'white_concrete')
fill(c, R(6, 10), (2, 3), [2], 'sea_lantern'); fill(c, R(6, 10), (2, 3), [3], 'light_blue_stained_glass')
door(c, 7, 14, 'north', 'oak', True); opening(c, [7], [13])
fill(c, [3], [1], R(7, 10), 'dark_oak_slab[type=top]'); c[3, 2, 8] = 'black_concrete'
for z in (7, 8, 9): chair(c, 7, z, 'west', 'spruce')
fill(c, (4, 5, 6), [1], (7, 8, 9), 'red_carpet')
fill(c, (10, 11), [1], (6, 7), TABLE); c[10, 2, 6] = 'cake'; chair(c, 9, 6, 'east'); chair(c, 12, 7, 'west'); chair(c, 11, 5, 'south'); chair(c, 10, 8, 'north')
c[12, 1, 12] = c[12, 2, 12] = c[11, 1, 12] = 'bookshelf'; c[11, 2, 12] = 'potted_fern'; c[3, 1, 12] = 'potted_dead_bush'
room('living_room', 5, c, [painting(12, 2, 10, 'west', 'wanderer'), painting(3, 3, 11, 'east', 'aztec')])

# low partitions: you see the lights above them, but not who stands behind
c = ground(); rng = random.Random(3)
for cx in (4, 11):
    for cz in (4, 11):
        wall(c, R(cx - 2, cx + 3), [cz], 2, 'light_gray_wool'); wall(c, [cx], R(cz - 2, cz + 3), 2, 'light_gray_wool')
        for sx in (-1, 1):
            for sz in (-1, 1):
                c[cx + sx, 1, cz + sz] = c[cx + 2 * sx, 1, cz + sz] = TABLE
                if rng.random() < .85: chair(c, cx + 2 * sx, cz + 2 * sz, 'north' if sz > 0 else 'south')
                if rng.random() < .35: c[cx + sx, 2, cz + sz] = rng.choice(['flower_pot', 'potted_dead_bush', 'white_carpet'])
room('open_plan', 18, c)

# the floor has sunk under ankle-deep water
c = ground(); rng = random.Random(5)
for x, z in ((3, 3), (11, 3), (3, 11), (11, 11)): wall(c, (x, x + 1), (z, z + 1), block=COLUMN)
for x in R(16):
    for z in R(16):
        if (x, 1, z) in c and c[x, 1, z] != 'air': continue
        far = math.hypot(x - 7.5, z - 7.5) + 1.1 * math.sin(x * 1.3) + 1.1 * math.cos(z * 1.1 + 1)
        if far < 6.3: c[x, 0, z] = 'mud_brick_slab[type=bottom,waterlogged=true]'
        elif far < 7.3: c[x, 0, z] = rng.choice(['brown_terracotta', 'mud', 'brown_terracotta'])
        if far < 6.8: c[x, 5, z] = DARK if rng.random() < .8 else 'brown_terracotta'
for x, z in ((5, 7), (9, 6), (8, 10)): c[x, 5, z] = 'backrooms:leaking_ceiling'
c[7, 5, 7] = SPOTLIGHT   # the only lamp, and darkness leaves it alone
room('flooded', 14, c)

# a way in that turns around itself, and a message in the middle
c = ground(); ring(c, 1, 14); ring(c, 4, 11); opening(c, (2, 3), [14]); opening(c, (9, 10), [4]); wall(c, [4], (12, 13))
fill(c, R(5, 11), [5], R(5, 11), DARK); wall(c, (7, 8), (7, 8), block=COLUMN); sign(c, 7, 2, 9, 'south', 'PLEASE', 'STOP', 'WALKING')
room('spiral', 10, c)

# ---------- halls ----------
HALLS = {}
def hall(name, weight, c, size, entities=()):
    HALLS[name] = weight; x, z = size[0] // 2, size[2] // 2
    for i in R(size[0]):   # nothing may show of the smaller rooms it replaces
        for j in R(size[2]): c.setdefault((i, 0, j), 'light_gray_terracotta'); c.setdefault((i, 5, j), CEILING)
    floor = c[x, 0, z]   # placed by its centre, so that it covers the same ground whichever way it is turned
    c[x, 0, z] = ('jigsaw[orientation=up_north]', {'id': (STR, 'minecraft:jigsaw'), 'name': (STR, 'backrooms:centre'), 'target': (STR, 'minecraft:empty'),
        'pool': (STR, 'minecraft:empty'), 'joint': (STR, 'aligned'), 'final_state': (STR, 'minecraft:' + floor)})
    save(name, c, size, entities)
def tall(n, top):
    """A square room that goes up through the ordinary ceiling to `top`, inside a shell of bedrock."""
    c = {}; edge = (0, n - 1)
    fill(c, R(n), R(1, top + 2), R(n), 'air')
    for x in R(n):
        for z in R(n):
            outside = x in edge or z in edge
            if outside: c[x, 5, z] = CEILING
            for y in R(6 if outside else top, top + 2): c[x, y, z] = 'bedrock'
            if not outside: c[x, top, z] = CEILING
    ring(c, 1, n - 2, top - 1)
    return c
def hanging(c, x, z, top, y, lamp):
    fill(c, [x], R(y + 1, top), [z], 'iron_chain[axis=y]'); c[x, y, z] = lamp

# a hall of columns, fifteen blocks high, with a few lamps
N, TOP = 48, 15
c = tall(N, TOP)
for at in (8, 23, 38):
    for edge in (1, N - 2): opening(c, R(at, at + 3), [edge]); opening(c, [edge], R(at, at + 3))
for x in R(7, 42, 8):
    for z in R(7, 42, 8):
        if (x, z) != (23, 23):
            wall(c, (x, x + 1), (z, z + 1), TOP - 1, COLUMN); fill(c, (x, x + 1), [1], (z, z + 1), BASE)
for x, z in ((12, 12), (36, 12), (12, 36), (36, 36)): hanging(c, x, z, TOP, 8, LIGHT)
hanging(c, 24, 24, TOP, 6, LIGHT); chair(c, 24, 24, 'south')
hall('great_hall', 10, c, (N, TOP + 2, N))

# rows of shelves, all of them row 4; some books are missing and leave a hole to look through
N, TOP = 32, 10
c = tall(N, TOP); rng = random.Random(4)
opening(c, R(14, 18), (1, N - 2)); opening(c, (1, N - 2), R(14, 18))
for z in (4, 7, 10, 13, 18, 21, 24, 27):
    for x0, x1 in ((4, 13), (18, 27)):
        for x in R(x0, x1 + 1):
            post = x in (x0, x1)
            for y in R(1, 7):
                roll = rng.random()
                c[x, y, z] = 'stripped_dark_oak_log[axis=y]' if post else 'bookshelf' if roll < .62 or y == 6 else f"chiseled_bookshelf[facing={rng.choice(['north', 'south'])}]" if roll < .86 else 'air'
    sign(c, 14, 2, z, 'east', 'ROW 4', wood='oak'); sign(c, 17, 2, z, 'west', 'ROW 4', wood='oak')
for x, z in ((15, 15), (8, 9), (23, 22), (22, 6)): hanging(c, x, z, TOP, 7, 'lantern[hanging=true]')
c[15, 1, 15] = 'lectern[facing=south]'; c[16, 1, 15] = 'candle[candles=3,lit=true]'; chair(c, 15, 17, 'north')
hall('archives', 10, c, (N, TOP + 2, N))

# twenty tables laid for nobody; on one of them, a cake with a candle
c = {}; fill(c, R(N), R(1, 5), R(N), 'air'); ring(c, 1, N - 2)
opening(c, R(13, 17), (1, N - 2)); opening(c, [1], R(8, 11)); opening(c, [1], R(21, 24)); opening(c, [N - 2], [15, 16])
for z in (6, 11, 20, 25):
    for x in (4, 9, 14, 19):
        fill(c, R(x, x + 3), [1], [z], TABLE)
        for i in R(3): chair(c, x + i, z - 1, 'south'); chair(c, x + i, z + 1, 'north')
c[10, 2, 20] = 'candle_cake[lit=true]'; c[10, 1, 21] = 'air'; chair(c, 11, 23, 'north')
for x, z in ((7, 15), (17, 15), (24, 15)): wall(c, (x, x + 1), (z, z + 1), block=COLUMN)
fill(c, [24], [1], R(4, 13), 'smooth_quartz'); fill(c, [24], [4], R(4, 13), WALL); wall(c, R(24, 30), (3, 13)); opening(c, [27], [13], 2)
for z in (5, 8, 11): c[24, 1, z] = 'cauldron'
fill(c, [28], [1], R(5, 12), 'smooth_quartz'); c[28, 1, 7] = c[28, 1, 8] = 'furnace[facing=west]'
sign(c, 23, 4, 7, 'west', "TODAY'S MENU", 'same as', 'yesterday'); c[29, 4, 4] = 'cobweb'
hall('cafeteria', 10, c, (N, 6, N))

# eighty blocks, one way; the lamps get rarer and the exit at the end is a sign on a wall
c = {}; L = 80
fill(c, R(L), R(1, 5), R(8), 'air'); wall(c, R(L), (1, 6)); fill(c, R(L), [4], R(1, 7), DARK); wall(c, [L - 1], R(1, 7), 3); fill(c, [L - 1], [4], R(1, 7), DARK)
for x in (2, 7, 13, 20, 29, 41): c[x, 4, 3] = c[x, 4, 4] = LIGHT
for i, x in enumerate(R(6, 74, 8)):
    north = i % 2 == 0; z, behind = (1, 0) if north else (6, 7)
    real = x in (22, 46)
    door(c, x, z, 'south' if north else 'north', 'dark_oak' if i % 3 else 'spruce', x == 38)
    if not real: wall(c, [x], [behind])
    sign(c, x + 1, 2, 2 if north else 5, 'south' if north else 'north', 'ROOM', str(min(101 + i, 105)))
sign(c, L - 2, 2, 3, 'west', 'EXIT', wood='birch', colour='green', glows=True)
hall('long_corridor', 10, c, (L, 6, 8))

# ---------- where they go ----------
def write(path, value):
    path = f'{DATA}/{path}.json'; os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: json.dump(value, f, indent=2, ensure_ascii=False); f.write('\n')
def change(path, edit):
    with open(f'{DATA}/{path}.json', encoding='utf-8') as f: value = json.load(f)
    edit(value); write(path, value)
def element(name, weight): return {'weight': weight, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'backrooms:' + name, 'processors': 'minecraft:empty', 'projection': 'rigid'}}
def add_all(values, new): values.extend(v for v in new if v not in values)

def join(pool):
    pool['elements'] = [e for e in pool['elements'] if e['element']['location'].split(':')[1] not in LAYOUTS] + [element(n, w) for n, w in LAYOUTS.items()]
change('worldgen/template_pool/office', join)
# One structure per room, so that /locate finds each of them by name. Every step is built on top of the one before:
# offices (surface_structures), rooms, halls, then the props and bodies (underground_decoration), then darkness and leaks.
for names, group, step, extra, placement in (
        # the game's default way to thin out structures removes whole rows of them; this one picks each place by itself
        (ROOMS, 'rooms', 'strongholds', {}, {'spacing': 2, 'separation': 1, 'frequency': 0.75, 'frequency_reduction_method': 'legacy_type_2', 'salt': 314159}),
        (HALLS, 'halls', 'underground_ores', {'start_jigsaw_name': 'backrooms:centre'}, {'spacing': 9, 'separation': 5, 'salt': 271828})):
    for name in names:
        write('worldgen/template_pool/' + name, {'fallback': 'minecraft:empty', 'elements': [element(name, 1)]})
        write('worldgen/structure/' + name, {'type': 'minecraft:jigsaw', 'biomes': 'backrooms:level0', 'step': step, 'spawn_overrides': {}, 'start_pool': 'backrooms:' + name, 'size': 1,
            'start_height': {'absolute': 2}, 'max_distance_from_center': 116, 'use_expansion_hack': False, **extra})
    write('worldgen/structure_set/' + group, {'structures': [{'structure': 'backrooms:' + n, 'weight': w} for n, w in names.items()], 'placement': {'type': 'minecraft:random_spread', **placement}})
# Bodies: one place in every 7 x 7 chunks. Version 8 had one in 4 x 4, and players met them all the time.
change('worldgen/structure_set/skulls', lambda s: s['placement'].update(spacing=7, separation=3))
change('dimension/level0', lambda d: add_all(d['generator']['settings']['structure_overrides'], ['backrooms:rooms', 'backrooms:halls']))

# In a hall there is no ceiling at the usual height: lamps, darkness and leaks must not hang in the air.
def only_on(block): return lambda f: f.update(allowed_placement={'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:' + block})
change('worldgen/feature/lights', only_on(CEILING))
for name in ('floor_east', 'floor_south'): change('worldgen/feature/' + name, only_on('light_gray_terracotta'))   # tiles and planks keep their own look
write('worldgen/processor_list/keep_open_ceilings', {'processors': [{'processor_type': 'minecraft:rule', 'rules': [{'input_predicate': {'predicate_type': 'minecraft:always_true'},
    'location_predicate': {'predicate_type': 'minecraft:block_match', 'block': 'minecraft:' + b}, 'output_state': 'minecraft:' + b} for b in LASTING]}]})
def keep_open_ceilings(pool):
    for e in pool['elements']: e['element']['processors'] = 'backrooms:keep_open_ceilings'
for name in ('darkness', 'leaks'): change('worldgen/template_pool/' + name, keep_open_ceilings)

change('tags/block/walls', lambda t: add_all(t['values'], ['minecraft:chiseled_bookshelf', 'minecraft:gray_concrete', 'minecraft:light_gray_wool', 'minecraft:quartz_bricks', 'minecraft:white_terracotta']))
change('tags/block/floor', lambda t: add_all(t['values'], ['minecraft:oak_planks', 'minecraft:polished_deepslate', 'minecraft:quartz_bricks']))
print('layouts', len(LAYOUTS), 'rooms', len(ROOMS), 'halls', len(HALLS))
