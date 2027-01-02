"""Turns the version 8 datapack (Minecraft 1.21.4) into the world data of the mod (26.4).

Run once, from the mod folder:  python -B tools/convert_v8.py   (then tools/rooms.py, which adds the new rooms)
The result lives in src/main/resources and is edited there from now on.
"""
import glob, json, os, shutil, sys
sys.path[:0] = ['tools', '..']
import journals, nbt

V8 = '../datapack/data/backrooms'
V8_PACK = '../resourcepack/assets/backrooms'
DATA = 'src/main/resources/data/backrooms'
ASSETS = 'src/main/resources/assets/backrooms'
DATA_VERSION = 5141   # Minecraft 26.4.1

def read(path):
    with open(path, encoding='utf-8') as f: return json.load(f)

def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, ensure_ascii=False); f.write('\n')

# ---------- rooms ----------
STR, INT, FLOAT, LIST, COMPOUND = 8, 3, 5, 9, 10
def state(name, **props):
    s = {'id': (STR, name)}
    if props: s['properties'] = (COMPOUND, {k: (STR, v) for k, v in props.items()})
    return s

COLOURS = ['red', 'yellow', 'green', 'blue']
SPECIAL = {'leak': {(1, 5, 1): state('backrooms:leaking_ceiling')}}
SPECIAL['reception'] = {(x, 3, 5): state('backrooms:signal_lamp', color=c, lit='false') for x, c in zip((5, 6, 9, 10), COLOURS)}
for c in COLOURS:
    SPECIAL['beacon_' + c] = {(8, 1 + i, 8): state('backrooms:wing_beacon', color=c, half=half, lit='false') for i, half in enumerate(('lower', 'upper'))}

# pose, direction (the clothes are drawn at random when the body is placed). The fourth one stood like a statue in version 8; here it lies on the floor.
BODIES = {'body_sit_a': ('sit', 20.0), 'body_sit_b': ('slump', 200.0), 'body_stand': ('stand', 70.0), 'body_skeleton': ('lie', 0.0)}

def sign_text(side):
    kind, lines = side['messages'][1]
    side['messages'] = (LIST, (STR, [json.loads(x) for x in lines]))

def room(path):
    name = os.path.basename(path)[:-4]
    d = nbt.load(path)
    palette = []
    for s in d['palette'][1][1]:
        new = {'id': s['Name']}
        if 'Properties' in s: new['properties'] = s['Properties']
        palette.append(new)
    blocks = d['blocks'][1][1]
    for b in blocks:
        pos = tuple(b['pos'][1][1])
        if pos in SPECIAL.get(name, {}):
            palette.append(SPECIAL[name][pos]); b['state'] = (INT, len(palette) - 1)
        if 'nbt' in b:
            for side in ('front_text', 'back_text'):
                if side in b['nbt'][1]: sign_text(b['nbt'][1][side][1])
    used = sorted({b['state'][1] for b in blocks})   # drop states nothing uses any more
    for b in blocks: b['state'] = (INT, used.index(b['state'][1]))
    entities = [e for e in d['entities'][1][1] if e['nbt'][1]['id'][1] == 'minecraft:painting']
    for e in entities: e['nbt'][1]['block_pos'] = (11, [n for n in e['blockPos'][1][1]])   # without it, the game writes an error for every painting it hangs
    if name in BODIES:
        pose, yaw = BODIES[name]
        entities = [{'pos': (LIST, (6, [1.5, 0.0, 1.5])), 'blockPos': (LIST, (INT, [1, 0, 1])), 'nbt': (COMPOUND, {
            'id': (STR, 'backrooms:corpse'), 'pose': (STR, pose), 'Rotation': (LIST, (FLOAT, [yaw, 0.0]))})}]
    out = {'DataVersion': (INT, DATA_VERSION), 'size': d['size'], 'palette': (LIST, (COMPOUND, [palette[i] for i in used])),
           'blocks': d['blocks'], 'entities': (LIST, (COMPOUND if entities else 0, entities))}
    os.makedirs(DATA + '/structure', exist_ok=True)
    nbt.save(f'{DATA}/structure/{name}.nbt', out)

for p in sorted(glob.glob(V8 + '/structure/*.nbt')): room(p)

# ---------- level ----------
def block(s):
    return {'id': s['Name'], **({'properties': s['Properties']} if 'Properties' in s else {})}
def provider(p):
    if p['type'] == 'minecraft:simple_state_provider': return block(p['state'])
    return {'type': 'minecraft:weighted', 'entries': [{'data': block(e['data']), 'weight': e['weight']} for e in p['entries']]}

for p in glob.glob(V8 + '/worldgen/configured_feature/*.json'):
    f = read(p); c = f['config']
    if 'layers' in c: c['layers'] = [{'height': l['height'], 'provider': provider(l['provider'])} for l in c['layers']]
    if 'state_provider' in c: c['state_provider'] = provider(c['state_provider']['fallback'])
    write(f'{DATA}/worldgen/feature/{os.path.basename(p)}', {'type': f['type'], **c})
for p in glob.glob(V8 + '/worldgen/placed_feature/*.json'):
    f = read(p)
    f['placement'] = [{'type': 'minecraft:offset', 'x': m['xz_spread'], 'y': m['y_spread'], 'z': m['xz_spread']} if m['type'] == 'minecraft:random_offset' else m
                      for m in f['placement']]
    write(f'{DATA}/worldgen/placed_feature/{os.path.basename(p)}', f)
for kind in ('structure', 'structure_set', 'template_pool'):
    for p in glob.glob(f'{V8}/worldgen/{kind}/*.json'): write(f'{DATA}/worldgen/{kind}/{os.path.basename(p)}', read(p))
write(DATA + '/dimension/level0.json', read(V8 + '/dimension/level0.json'))

old = read(V8 + '/worldgen/biome/level0.json')
colour = lambda n: '#%06x' % n
write(DATA + '/worldgen/biome/level0.json', {
    'attributes': {
        'minecraft:audio/ambient_sounds': {'mood': {'sound': 'minecraft:ambient.cave', 'tick_delay': 6000, 'block_search_extent': 8, 'offset': 2.0}},
        'minecraft:audio/background_music': {}, 'minecraft:audio/music_volume': 0.0,
        'minecraft:visual/fog_color': colour(old['effects']['fog_color']), 'minecraft:visual/sky_color': colour(old['effects']['sky_color'])},
    'carvers': [], 'temperature': old['temperature'], 'downfall': old['downfall'], 'has_precipitation': False,
    'effects': {'water_color': colour(old['effects']['water_color'])}, 'features': old['features']})
never = {'can_set_spawn': 'never', 'can_sleep': 'never', 'destroy_on_use': True}
write(DATA + '/dimension_type/level0.json', {
    'ambient_light': 0.02,
    'attributes': {
        'minecraft:gameplay/bed_rule': never, 'minecraft:gameplay/straw_bed_rule': never,
        'minecraft:gameplay/can_start_raid': False, 'minecraft:gameplay/respawn_anchor_works': False,
        'minecraft:visual/fog_start_distance': 10.0, 'minecraft:visual/fog_end_distance': 96.0,
        'minecraft:visual/sky_light_factor': 0.0},
    'cardinal_light': 'nether', 'coordinate_scale': 1.0, 'has_ceiling': True, 'has_ender_dragon_fight': False, 'has_fixed_time': True,
    'has_skylight': False, 'height': 32, 'logical_height': 32, 'min_y': 0, 'infiniburn': '#minecraft:infiniburn_overworld',
    'monster_spawn_block_light_limit': 0, 'monster_spawn_light_level': 0, 'skybox': 'none'})

# ---------- loot ----------
ITEMS = {'minecraft:flint': 'backrooms:battery', 'minecraft:carrot_on_a_stick': 'backrooms:flashlight',
         'minecraft:item_frame': 'backrooms:chalk', 'minecraft:honey_bottle': 'backrooms:almond_water'}
def entry(e):
    out = {'type': e['type'], 'name': ITEMS.get(e['name'], e['name']), 'weight': e.get('weight', 1)}
    change = [{'type': f['function'], **{k: v for k, v in f.items() if k != 'function'}} for f in e.get('functions', []) if f['function'] != 'minecraft:set_components']
    if change: out['modifier'] = change[0] if len(change) == 1 else change
    return out
for name in ('barrel', 'explorer'):
    t = read(f'{V8}/loot_table/{name}.json')
    write(f'{DATA}/loot_table/{name}.json', {'type': t['type'], 'pools': [{'rolls': p['rolls'], 'entries': [entry(e) for e in p['entries']]} for p in t['pools']]})

# ---------- block groups ----------
# The walls are mostly stripped bamboo. Version 8 forgot it here, so Steve and the knocking only knew the columns and bookshelves.
write(DATA + '/tags/block/walls.json', {'values': ['minecraft:stripped_bamboo_block', 'minecraft:cut_sandstone', 'minecraft:smooth_sandstone', 'minecraft:bookshelf']})
write(DATA + '/tags/block/floor.json', read(V8 + '/tags/block/floor.json'))
write(DATA + '/tags/block/opaque.json', read(V8 + '/tags/block/opaque.json'))

# ---------- stories ----------
journals.check()
write(DATA + '/journals.json', [{'title': j['title'], 'author': j['author'], 'role': j['role'], 'pages': j['pages']} for j in journals.JOURNALS])

# ---------- sounds: only the ones the game plays ----------
PLAYED = ['ambient.hum', 'deep.drone', 'phone.ring', 'wall.knock', 'step.carpet', 'stalker.drop', 'soft.click']
WITH_SUBTITLE = ['phone.ring', 'wall.knock', 'step.carpet', 'deep.drone']
v8 = read(V8_PACK + '/sounds.json'); sounds = {}
os.makedirs(ASSETS + '/sounds', exist_ok=True)
for name in PLAYED:
    files = [s if isinstance(s, str) else s['name'] for s in v8[name]['sounds']]
    sounds[name] = {**({'subtitle': 'subtitles.backrooms.' + name} if name in WITH_SUBTITLE else {}), 'sounds': files}
    for f in files: shutil.copy(f"{V8_PACK}/sounds/{f.split(':')[1]}.ogg", ASSETS + '/sounds/')
for n in (1, 2, 3): sounds[f'tape.{n}'] = {'subtitle': 'subtitles.backrooms.tape', 'sounds': [f'backrooms:tape_{n}']}   # made by tools/tapes.py
write(ASSETS + '/sounds.json', sounds)
print('rooms', len(glob.glob(DATA + '/structure/*.nbt')), 'stories', len(journals.JOURNALS), 'sounds', len(os.listdir(ASSETS + '/sounds')))
