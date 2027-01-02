"""Builds the level with the mod's own blocks: wallpaper, carpet, ceiling tiles, neon lamps, office furniture.

Run from the mod folder, last of the three:  python -B tools/convert_v8.py, tools/rooms.py, tools/blocks.py
The rooms are drawn with blocks of the game; this script trades them for ours, in the rooms and in the rules that
generate the level, and adds wear: stains, torn paper, sockets, worn carpet, a few screens that are still on.
"""
import glob, json, os, random, sys
sys.path[:0] = ['tools']
import nbt

DATA = 'src/main/resources/data/backrooms'
GAME = 'src/main/resources/data/minecraft'
STR, INT, LIST, COMPOUND = 8, 3, 9, 10
R = range
OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
SIDES = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OURS = 'wallpaper torn_wallpaper damp_wallpaper wallpaper_skirting wallpaper_outlet plaster plaster_skirting cubicle_wall'.split()
CARPETS = ['office_carpet', 'worn_office_carpet', 'damp_office_carpet']
TILES = ['ceiling_tile', 'old_ceiling_tile', 'stained_ceiling_tile', 'ceiling_vent']
LIGHTS = ['fluorescent_light', 'faulty_light', 'cold_light']
FURNITURE = ['exit_sign', 'office_chair', 'office_table', 'filing_cabinet', 'old_computer', 'server_rack']

def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: json.dump(value, f, indent=2, ensure_ascii=False); f.write('\n')
def change(path, edit):
    path = f'{DATA}/{path}.json'
    with open(path, encoding='utf-8') as f: value = json.load(f)
    edit(value); write(path, value)
def ours(name, **props): return f'backrooms:{name}', props

# ---------- rooms ----------
SAME = {'stripped_bamboo_block': 'wallpaper', 'light_gray_terracotta': 'office_carpet', 'dripstone_block': 'office_carpet', 'brown_wool': 'damp_office_carpet', 'packed_mud': 'stained_ceiling_tile',
        'light_gray_wool': 'cubicle_wall', 'mushroom_stem': 'ceiling_tile', 'brown_mushroom_block': 'old_ceiling_tile'}
LAMPS = {'ochre_froglight': 'fluorescent_light', 'redstone_lamp': 'faulty_light', 'pearlescent_froglight': 'cold_light', 'sea_lantern': 'cold_light'}
TABLES = ('spruce_trapdoor', 'dark_oak_trapdoor', 'birch_trapdoor')

def trade(name, size, c):
    """c: (x, y, z) -> [block, properties, nbt]. Names of the game come without their namespace."""
    floor = 0 if size[1] <= 4 else 1   # the first layer above the floor
    old = {at: b[0] for at, b in c.items()}
    for (x, y, z), b in c.items():
        block, props = b[0], b[1]
        if block in SAME: b[:2] = ours(SAME[block])
        elif block == 'mud' and name == 'leak': b[:2] = ours('damp_office_carpet')
        elif block == 'brown_terracotta': b[:2] = ours('damp_office_carpet' if y == 0 else 'stained_ceiling_tile')
        elif block == 'cut_sandstone': b[:2] = ours('plaster_skirting' if old.get((x, y + 1, z)) == 'smooth_sandstone' else 'wallpaper_skirting')
        elif block == 'smooth_sandstone': b[:2] = ours('plaster_skirting' if y == floor and name != 'flooded' else 'plaster')
        elif block in LAMPS:
            along_z = any(old.get((x, y, z + d)) == block for d in (-1, 1)) and not any(old.get((x + d, y, z)) == block for d in (-1, 1))
            b[:2] = ours(LAMPS[block], axis='z' if along_z else 'x', lit='true')
        elif block == 'oak_stairs' and name != 'living_room': b[:2] = ours('office_chair', facing=OPPOSITE[props['facing']])   # the back of the stairs was the back of the chair
        elif block in TABLES and props.get('half') == 'top': b[:2] = ours('office_table')

def cabinet(c, x, y, z, facing): c[x, y, z] = [*ours('filing_cabinet', facing=facing), None]
def computer(c, x, y, z, facing):
    below = c.get((x, y - 1, z)); assert below and below[0] == 'backrooms:office_table', (x, y, z, below)
    c[x, y, z] = [*ours('old_computer', facing=facing, lit='false'), None]

def furnish(name, c):
    if name.startswith('corner_office'):
        for (x, y, z), b in list(c.items()):
            if b[0] == 'bookshelf' and z == 3 and y <= 1: cabinet(c, x, y, z, 'south')
        desk = sorted(at for at, b in c.items() if b[0] == 'backrooms:office_table')
        x, y, z = desk[len(desk) // 2]; computer(c, x, y + 1, z, 'north')
    elif name.startswith('twin_offices'):
        desk = sorted(at for at, b in c.items() if b[0] == 'backrooms:office_table')
        for x, y, z in (desk[0], desk[-1]): computer(c, x, y + 1, z, 'south')
    elif name == 'server_room':
        for (x, y, z), b in list(c.items()):
            if z in (4, 7, 10) and 4 <= x <= 11 and 1 <= y <= 3 and b[0] != 'air': c[x, y, z] = [*ours('server_rack', facing='south' if z == 4 else 'north'), None]
    elif name == 'cubicles':
        desk = sorted(at for at, b in c.items() if b[0] == 'backrooms:office_table')
        for x, y, z in (desk[0], desk[3]): computer(c, x, y + 1, z, 'south')
    elif name == 'open_plan':
        rng = random.Random(6)
        for cx in (4, 11):
            for cz in (4, 11):
                for sx in (-1, 1):
                    for sz in (-1, 1):
                        if c[cx + sx, 2, cz + sz][0] == 'air' and rng.random() < .6: computer(c, cx + sx, 2, cz + sz, 'south' if sz > 0 else 'north')
    elif name == 'desk':
        for at in list(c): c[at] = ['air', {}, None]
        for x in (1, 2, 3): c[x, 0, 2] = [*ours('office_table'), None]
        computer(c, 2, 1, 2, 'south'); c[2, 0, 3] = [*ours('office_chair', facing='north'), None]; cabinet(c, 4, 0, 2, 'south')
    elif name == 'exit_sign':
        for at, b in list(c.items()):
            if b[0] == 'birch_wall_sign': c[at] = [*ours('exit_sign', facing=b[1]['facing']), None]
    elif name == 'long_corridor':
        at, = [at for at, b in c.items() if b[0] == 'birch_wall_sign']; c[at] = ['air', {}, None]
        c[at[0], 3, at[2]] = [*ours('exit_sign', facing='west'), None]
    elif name == 'archives':   # at the ends of the aisles, drawers nobody closed
        for x, facing in ((2, 'east'), (29, 'west')):
            for z in (5, 6, 11, 12, 19, 20, 25, 26):
                for y in (1, 2):
                    if c[x, y, z][0] == 'air': cabinet(c, x, y, z, facing)

def join_tables(c):
    for (x, y, z), b in c.items():
        if b[0] == 'backrooms:office_table':
            b[1] = {side: str(c.get((x + dx, y, z + dz), [''])[0] == 'backrooms:office_table').lower() for side, (dx, dz) in SIDES.items()}

short = lambda name: name.removeprefix('minecraft:')
traded = {}
for path in sorted(glob.glob(f'{DATA}/structure/**/*.nbt', recursive=True)):
    name = os.path.basename(path)[:-4]; d = nbt.load(path); states = []
    for s in d['palette'][1][1]: states.append((short(s['id'][1]), {k: v[1] for k, v in s['properties'][1].items()} if 'properties' in s else {}))
    c = {}
    for b in d['blocks'][1][1]:
        block, props = states[b['state'][1]]; c[tuple(b['pos'][1][1])] = [block, dict(props), b.get('nbt')]
    trade(name, d['size'][1][1], c); furnish(name, c); join_tables(c)
    palette, blocks = [], []
    for at, (block, props, data) in sorted(c.items(), key=lambda e: (e[0][1], e[0][2], e[0][0])):
        state = (block if ':' in block else 'minecraft:' + block, tuple(sorted(props.items())))
        if state not in palette: palette.append(state)
        entry = {'pos': (LIST, (INT, list(at))), 'state': (INT, palette.index(state))}
        if data:
            final = data[1].get('final_state')
            if final and short(final[1]) in SAME: data[1]['final_state'] = (STR, 'backrooms:' + SAME[short(final[1])])
            entry['nbt'] = data
        blocks.append(entry)
        if state[0].startswith('backrooms:'): traded[state[0]] = traded.get(state[0], 0) + 1
    d['palette'] = (LIST, (COMPOUND, [{'id': (STR, n), **({'properties': (COMPOUND, {k: (STR, v) for k, v in p})} if p else {})} for n, p in palette]))
    d['blocks'] = (LIST, (COMPOUND, blocks))
    nbt.save(path, d)

# ---------- wear: what a room changes each time it is built ----------
ALWAYS = {'predicate_type': 'minecraft:always_true'}
def sometimes(block, chance): return {'predicate_type': 'minecraft:random_block_match', 'block': block, 'probability': chance}
def exactly(block, **props): return {'predicate_type': 'minecraft:blockstate_match', 'block_state': {'id': block, 'properties': props}}
def state(block, **props): return {'id': block, 'properties': props} if props else block
def rule(room, level, output): return {'input_predicate': room, 'location_predicate': level, 'output_state': output}
def rules(path, *all_rules): write(f'{DATA}/worldgen/processor_list/{path}.json', {'processors': [{'processor_type': 'minecraft:rule', 'rules': list(all_rules)}]})

rules('worn', rule(sometimes('backrooms:wallpaper_skirting', .035), ALWAYS, 'backrooms:wallpaper_outlet'), rule(sometimes('backrooms:wallpaper', .012), ALWAYS, 'backrooms:torn_wallpaper'),
      *(rule({'predicate_type': 'minecraft:random_blockstate_match', 'block_state': {'id': 'backrooms:old_computer', 'properties': {'facing': f, 'lit': 'false'}}, 'probability': .12}, ALWAYS,
             state('backrooms:old_computer', facing=f, lit='true')) for f in SIDES))
def worn(pool):
    for e in pool['elements']:
        if e['element'].get('processors') == 'minecraft:empty': e['element']['processors'] = 'backrooms:worn'
with open(f'{DATA}/worldgen/structure_set/rooms.json', encoding='utf-8') as f: names = [s['structure'] for s in json.load(f)['structures']]
with open(f'{DATA}/worldgen/structure_set/halls.json', encoding='utf-8') as f: names += [s['structure'] for s in json.load(f)['structures']]
for name in ['office', 'clutter'] + [n.split(':')[1] for n in names]: change('worldgen/template_pool/' + name, worn)

# A hall has no ceiling at the usual height, and a few lamps and ceilings are not to be touched.
def keep(block, **props): return rule(ALWAYS, exactly(block, **props) if props else {'predicate_type': 'minecraft:block_match', 'block': block}, state(block, **props))
SPARED = [keep(b) for b in ('minecraft:air', 'minecraft:white_concrete', 'minecraft:black_concrete')] + [keep('backrooms:cold_light', axis=a, lit='true') for a in 'xz']
rules('keep_open_ceilings', *SPARED)
# Darkness puts the lamps out, and leaves them where they are.
rules('lights_out', *SPARED, *(keep('backrooms:' + t) for t in TILES[1:]),
      *(rule(ALWAYS, exactly('backrooms:' + lamp, axis=a, lit=lit), state('backrooms:fluorescent_light', axis=a, lit='false')) for lamp in LIGHTS[:2] for a in 'xz' for lit in ('true', 'false')))
def lights_out(pool):
    for e in pool['elements']: e['element']['processors'] = 'backrooms:lights_out'
change('worldgen/template_pool/darkness', lights_out)

# ---------- floors, lamps and stains, chunk by chunk ----------
def is_one_of(*blocks, offset=None): return {'type': 'minecraft:matching_blocks', 'blocks': ['backrooms:' + b for b in blocks], **({'offset': offset} if offset else {})}
def either(*choices): return {'type': 'minecraft:weighted', 'entries': [{'data': d, 'weight': w} for d, w in choices]}
def patch(radius, target, provider, half_height=0):
    return {'type': 'minecraft:disk', 'half_height': half_height, 'radius': {'type': 'minecraft:uniform', 'min_inclusive': radius[0], 'max_inclusive': radius[1]}, 'target': target, 'state_provider': provider}
def feature(name, value): write(f'{DATA}/worldgen/feature/{name}.json', value)
def placed(name, count, y):
    write(f'{DATA}/worldgen/placed_feature/{name}.json', {'feature': 'backrooms:' + name, 'placement': [{'type': 'minecraft:count', 'count': count}, {'type': 'minecraft:in_square'},
        {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:constant', 'value': {'absolute': y}}}]})
def own(name, **props): return {'id': 'backrooms:' + name, **({'properties': props} if props else {})}

feature('damp', patch((1, 3), is_one_of('office_carpet', 'worn_office_carpet'), own('damp_office_carpet')))
feature('worn_carpet', patch((1, 2), is_one_of('office_carpet'), either((own('worn_office_carpet'), 3), (own('office_carpet'), 1))))
lamp = either((own('fluorescent_light', axis='x', lit='true'), 92), (own('fluorescent_light', axis='x', lit='false'), 4), (own('faulty_light', axis='x', lit='true'), 4))
feature('lights', {'type': 'minecraft:block_column', 'direction': 'east', 'allowed_placement': is_one_of('ceiling_tile'), 'prioritize_tip': False,
    'layers': [{'height': 2, 'provider': lamp}, {'height': 6, 'provider': own('ceiling_tile')}, {'height': 2, 'provider': lamp}]})
# Water comes through the ceiling: the tiles turn yellow, and it runs down the paper of the wall below (never in the middle of a high wall).
feature('ceiling_stain', patch((1, 2), {'type': 'minecraft:any_of', 'predicates': [is_one_of('ceiling_tile'),
        {'type': 'minecraft:all_of', 'predicates': [is_one_of('wallpaper'), {'type': 'minecraft:not', 'predicate': is_one_of('wallpaper', 'damp_wallpaper', offset=[0, 1, 0])}]}]},
    {'type': 'minecraft:rule_based', 'fallback': own('damp_wallpaper'), 'rules': [{'if_true': is_one_of('ceiling_tile'), 'then': either((own('stained_ceiling_tile'), 1), (own('old_ceiling_tile'), 2))}]}, 1))
feature('vent', {'type': 'minecraft:block_column', 'direction': 'east', 'allowed_placement': is_one_of('ceiling_tile'), 'prioritize_tip': False, 'layers': [{'height': 1, 'provider': own('ceiling_vent')}]})
placed('worn_carpet', 2, 1); placed('ceiling_stain', 2, 6); placed('vent', 1, 6)
for old in ('feature/floor_*', 'placed_feature/floor_*'):   # the lines version 8 drew on the floor, in place of a carpet
    for path in glob.glob(f'{DATA}/worldgen/{old}.json'): os.remove(path)
change('worldgen/biome/level0', lambda b: b['features'].__setitem__(-1, ['backrooms:' + f for f in ('worn_carpet', 'damp', 'lights_a', 'lights_b', 'ceiling_stain', 'vent')]))
def layers(d):
    for l in d['generator']['settings']['layers']:
        if short(l['block']) in SAME: l['block'] = 'backrooms:' + SAME[short(l['block'])]
change('dimension/level0', layers)

# ---------- groups of blocks, and what they drop ----------
def add(path, names, root=DATA):
    path = f'{root}/tags/block/{path}.json'; values = []
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f: values = json.load(f)['values']
    write(path, {'values': values + [n for n in ('backrooms:' + n for n in names) if n not in values]})
add('walls', OURS); add('floor', CARPETS); add('opaque', TILES + LIGHTS + ['filing_cabinet', 'server_rack'])
add('mineable/axe', OURS[:5] + OURS[7:] + ['office_table'], GAME)
add('mineable/pickaxe', OURS[5:7] + TILES + LIGHTS + ['leaking_ceiling', 'exit_sign', 'filing_cabinet', 'old_computer', 'server_rack'], GAME)
# What the game calls solid is a tag. Without it the flat generator lays floor and ceiling last, and no lamp finds a ceiling to hang in.
add('blocks_motion_no_leaves', OURS + CARPETS + TILES + LIGHTS + FURNITURE[1:] + ['leaking_ceiling', 'signal_lamp', 'wing_beacon'], GAME)
for name in OURS + CARPETS + TILES + LIGHTS + FURNITURE:
    write(f'{DATA}/loot_table/blocks/{name}.json', {'type': 'minecraft:block', 'pools': [{'condition': {'type': 'minecraft:survives_explosion'}, 'entries': [{'type': 'minecraft:item', 'name': 'backrooms:' + name}], 'rolls': 1}],
        'random_sequence': 'backrooms:blocks/' + name})
print({k.split(':')[1]: v for k, v in sorted(traded.items(), key=lambda e: -e[1])})
