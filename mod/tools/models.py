"""Writes the block states, models and texts of the mod. From the mod folder:  python -B tools/models.py"""
import json, os
A = 'src/main/resources/assets/backrooms'

def write(path, value):
    os.makedirs(os.path.dirname(f'{A}/{path}'), exist_ok=True)
    with open(f'{A}/{path}.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, ensure_ascii=False); f.write('\n')

SIDES = ('down', 'up', 'north', 'south', 'west', 'east')
def box(a, b, texture, light=0, faces=SIDES):
    return {'from': a, 'to': b, **({'light_emission': light} if light else {}), 'faces': {f: {'texture': texture} for f in faces}}

# ---------- items ----------
for name in ('battery', 'chalk', 'flashlight', 'flashlight_on', 'almond_water', 'cassette'):
    write(f'models/item/{name}', {'parent': 'minecraft:item/handheld' if 'flash' in name else 'minecraft:item/generated', 'textures': {'layer0': f'backrooms:item/{name}'}})
plain = lambda name: {'type': 'minecraft:model', 'model': f'backrooms:item/{name}'}
for name in ('battery', 'chalk', 'almond_water', 'cassette'): write(f'items/{name}', {'model': plain(name)})
write('items/flashlight', {'model': {'type': 'minecraft:condition', 'property': 'minecraft:has_component', 'component': 'backrooms:lit',
                                     'on_true': plain('flashlight_on'), 'on_false': plain('flashlight')}})

# ---------- chalk: one model for each of the 8 directions, on a floor, a ceiling or a wall ----------
# The straight drawing points to the top of the texture, the diagonal one to its top right corner.
def chalk(kind, turn):
    straight = turn % 2 == 0
    if kind == 'floor': side, a, b, quarter = 'up', [0, 0.1, 0], [16, 0.1, 16], turn // 2
    elif kind == 'wall': side, a, b, quarter = 'north', [0, 0, 15.9], [16, 16, 15.9], turn // 2
    else: side, a, b, quarter = 'down', [0, 15.9, 0], [16, 15.9, 16], (2 - turn // 2) % 4 if straight else (1 - turn // 2) % 4
    face = {'uv': [0, 0, 16, 16], 'texture': '#chalk', **({'rotation': quarter * 90} if quarter else {})}
    return {'ambientocclusion': False, 'textures': {'chalk': f"backrooms:block/chalk_mark{'' if straight else '_diagonal'}", 'particle': 'minecraft:block/calcite'},
            'elements': [{'from': a, 'to': b, 'shade': False, 'light_emission': 9, 'faces': {side: face}}]}
variants = {}
for turn in range(8):
    for kind in ('floor', 'wall', 'ceiling'): write(f'models/block/chalk/{kind}_{turn}', chalk(kind, turn))
    for facing, kind, y in (('up', 'floor', 0), ('down', 'ceiling', 0), ('north', 'wall', 0), ('east', 'wall', 90), ('south', 'wall', 180), ('west', 'wall', 270)):
        variants[f'facing={facing},rotation={turn}'] = {'model': f'backrooms:block/chalk/{kind}_{turn}', **({'y': y} if y else {})}
write('blockstates/chalk_mark', {'variants': variants})

# ---------- beacons and their lamps ----------
COLOURS = ('red', 'yellow', 'green', 'blue')
write('models/block/wing_beacon_base', {'parent': 'minecraft:block/cube_bottom_top',
      'textures': {'top': 'backrooms:block/wing_beacon_base', 'bottom': 'backrooms:block/wing_beacon_base', 'side': 'backrooms:block/wing_beacon_slot'}})
beacon, lamp = {}, {}
for c in COLOURS:
    for lit in (False, True):
        on = '_on' if lit else ''
        write(f'models/block/wing_beacon_{c}{on}', {'parent': 'minecraft:block/block', 'textures': {
            'base': 'backrooms:block/wing_beacon_base', 'glass': f'minecraft:block/{c}_stained_glass', 'core': f'minecraft:block/{c}_concrete' if lit else 'minecraft:block/gray_concrete', 'particle': f'minecraft:block/{c}_stained_glass'},
            'elements': [box([3, 0, 3], [13, 2, 13], '#base'), box([6, 2, 6], [10, 16 if lit else 10, 10], '#core', 15 if lit else 0),
                         box([2, 1, 2], [14, 16, 14], '#glass', 8 if lit else 0)]})
        beacon[f'color={c},half=lower,lit={str(lit).lower()}'] = {'model': 'backrooms:block/wing_beacon_base'}
        beacon[f'color={c},half=upper,lit={str(lit).lower()}'] = {'model': f'backrooms:block/wing_beacon_{c}{on}'}
        lamp[f'color={c},lit={str(lit).lower()}'] = {'model': f'backrooms:block/signal_lamp_{c}{on}'}
    cube = box([0, 0, 0], [16, 16, 16], '#all', 15)
    for side in SIDES: cube['faces'][side]['cullface'] = side
    write(f'models/block/signal_lamp_{c}', {'parent': 'minecraft:block/cube_all', 'textures': {'all': f'backrooms:block/signal_lamp_{c}'}})
    write(f'models/block/signal_lamp_{c}_on', {'parent': 'minecraft:block/block', 'textures': {'all': f'backrooms:block/signal_lamp_{c}_on', 'particle': '#all'}, 'elements': [cube]})
write('blockstates/wing_beacon', {'variants': beacon})
write('blockstates/signal_lamp', {'variants': lamp})

# ---------- what the offices are built of ----------
# A ceiling is always seen from below, where the game draws everything at half brightness: these blocks skip that shade.
def ceiling(texture, light=0):
    cube = {**box([0, 0, 0], [16, 16, 16], '#all', light), 'shade': False}
    for side in SIDES: cube['faces'][side]['cullface'] = side
    return {'parent': 'minecraft:block/block', 'textures': {'all': f'backrooms:block/{texture}', 'particle': '#all'}, 'elements': [cube]}
def cube(texture): return {'parent': 'minecraft:block/cube_all', 'textures': {'all': f'backrooms:block/{texture}'}}
def skirted(texture, top): return {'parent': 'minecraft:block/cube_bottom_top', 'textures': {'side': f'backrooms:block/{texture}', 'top': f'backrooms:block/{top}', 'bottom': f'backrooms:block/{top}'}}
def part(a, b, texture, uv, light=0, shade=True, **own):
    """A box whose faces all show the same piece of a texture, except the ones named in `own`."""
    faces = {f: {'uv': uv, 'texture': texture} for f in SIDES}
    for f, (t, piece) in own.items(): faces[f] = {'uv': piece, 'texture': t}
    return {'from': a, 'to': b, **({'light_emission': light} if light else {}), **({} if shade else {'shade': False}), 'faces': faces}
def furniture(particle, textures, *parts): return {'parent': 'minecraft:block/block', 'textures': {**{k: f'backrooms:block/{v}' for k, v in textures.items()}, 'particle': f'backrooms:block/{particle}'}, 'elements': list(parts)}
def model(name, turn=0, weight=1): return {'model': f'backrooms:block/{name}', **({'y': turn} if turn else {}), **({'weight': weight} if weight > 1 else {})}
def building(name, variants, in_hand=None):
    write(f'blockstates/{name}', variants if 'multipart' in variants else {'variants': variants})
    write(f'items/{name}', {'model': {'type': 'minecraft:model', 'model': f'backrooms:block/{in_hand or name}'}})
QUARTERS = (0, 90, 180, 270)
FACING = dict(zip(('north', 'east', 'south', 'west'), QUARTERS))

for name in ('wallpaper', 'wallpaper_aged', 'wallpaper_aged_2', 'wallpaper_scratched', 'torn_wallpaper', 'damp_wallpaper', 'plaster', 'plaster_cracked',
             'office_carpet', 'office_carpet_2', 'worn_office_carpet', 'damp_office_carpet'): write(f'models/block/{name}', cube(name))
for name, top in (('wallpaper_skirting', 'wallpaper'), ('wallpaper_outlet', 'wallpaper'), ('plaster_skirting', 'plaster')): write(f'models/block/{name}', skirted(name, top))
building('wallpaper', {'': [model('wallpaper', weight=12), model('wallpaper_aged', weight=2), model('wallpaper_aged_2', weight=2), model('wallpaper_scratched')]})
building('plaster', {'': [model('plaster', weight=9), model('plaster_cracked')]})
building('office_carpet', {'': [model(n, q) for n in ('office_carpet', 'office_carpet_2') for q in QUARTERS]})
for name in ('worn_office_carpet', 'damp_office_carpet'): building(name, {'': [model(name, q) for q in QUARTERS]})
for name in ('torn_wallpaper', 'damp_wallpaper', 'wallpaper_skirting', 'wallpaper_outlet', 'plaster_skirting'): building(name, {'': model(name)})

for name in ('ceiling_tile', 'ceiling_tile_2', 'old_ceiling_tile', 'stained_ceiling_tile', 'ceiling_vent'): write(f'models/block/{name}', ceiling(name))
building('ceiling_tile', {'': [model('ceiling_tile'), model('ceiling_tile_2')]})
for name in ('old_ceiling_tile', 'stained_ceiling_tile', 'ceiling_vent'): building(name, {'': model(name)})
for name, on in (('fluorescent_light', 'fluorescent_light_on'), ('faulty_light', 'faulty_light_on'), ('cold_light', 'cold_light')):
    off = 'fluorescent_light' if name == 'cold_light' else name
    for texture, light in ((on, 15), (off, 0)): write(f'models/block/{texture}', ceiling(texture, light))
    building(name, {f'axis={axis},lit={lit}': model(texture, turn) for axis, turn in (('x', 0), ('z', 90)) for lit, texture in (('true', on), ('false', off))}, on)

dark = [1, 9, 3, 15]
write('models/block/exit_sign', furniture('exit_sign', {'all': 'exit_sign'}, part([1, 4, 14], [15, 12, 16], '#all', dark, 11, False, north=('#all', [0, 0, 16, 8]))))
metal = [1, 13, 3, 15]
write('models/block/office_chair', furniture('office_chair', {'all': 'office_chair'},
    part([3, 8, 3], [13, 10, 13], '#all', [0, 0, 10, 2], up=('#all', [2, 1, 12, 11])), part([3, 11, 12], [13, 20, 14], '#all', [0, 0, 2, 9], north=('#all', [2, 1, 12, 10]), south=('#all', [3, 2, 13, 11])),
    part([7, 2, 7], [9, 8, 9], '#all', metal), part([7, 7, 12.5], [9, 11, 13.5], '#all', metal),
    part([3, 1, 7], [13, 2, 9], '#all', metal), part([7, 1, 3], [9, 2, 13], '#all', metal),
    *(part(a, b, '#all', metal) for a, b in (([3, 0, 7], [4, 1, 9]), ([12, 0, 7], [13, 1, 9]), ([7, 0, 3], [9, 1, 4]), ([7, 0, 12], [9, 1, 13])))))
table = {'top': 'office_table', 'side': 'office_table_side'}
board = part([0, 14, 0], [16, 16, 16], '#side', [0, 0, 16, 2], up=('#top', [0, 0, 16, 16]), down=('#top', [0, 0, 16, 16]))
def leg(x, z): return part([x, 0, z], [x + 2, 14, z + 2], '#side', [0, 2, 2, 16])
write('models/block/office_table', furniture('office_table', table, board))
write('models/block/office_table_leg', furniture('office_table', table, leg(1, 1)))
write('models/block/office_table_alone', furniture('office_table', table, board, leg(1, 1), leg(13, 1), leg(1, 13), leg(13, 13)))
building('office_table', {'multipart': [{'apply': model('office_table')}] + [{'when': {a: 'false', b: 'false'}, 'apply': model('office_table_leg', q)}
    for a, b, q in (('north', 'west', 0), ('north', 'east', 90), ('south', 'east', 180), ('south', 'west', 270))]}, 'office_table_alone')
write('models/block/filing_cabinet', furniture('filing_cabinet_side', {'front': 'filing_cabinet_front', 'side': 'filing_cabinet_side'},
    part([1, 0, 1], [15, 16, 16], '#side', [0, 0, 16, 16], north=('#front', [0, 0, 16, 16]))))
for on in ('', '_on', '_tape'):   # switched off, switched on, playing a cassette
    write(f'models/block/old_computer{on}', furniture('old_computer', {'case': 'old_computer', 'screen': f'old_computer_screen{on}'},
        part([2, 0, 1], [14, 1, 5], '#case', [0, 1, 12, 2], up=('#case', [0, 11, 16, 15])), part([2, 0, 6], [14, 2, 15], '#case', [0, 1, 12, 3], up=('#case', [0, 1, 12, 10])),
        part([3, 2, 6], [13, 12, 14], '#case', [1, 1, 9, 10]),
        {'from': [3, 2, 5.9], 'to': [13, 12, 5.9], **({'light_emission': 12, 'shade': False} if on else {}), 'faces': {'north': {'uv': [0, 0, 12, 10], 'texture': '#screen'}}}))
write('models/block/cubicle_wall', skirted('cubicle_wall', 'cubicle_wall_top')); building('cubicle_wall', {'': model('cubicle_wall')})
rack = {**box([0, 0, 0], [16, 16, 16], '#side'), 'light_emission': 7}
for side in SIDES: rack['faces'][side]['cullface'] = side
rack['faces']['north']['texture'] = '#front'
write('models/block/server_rack', furniture('server_rack_side', {'front': 'server_rack_front', 'side': 'server_rack_side'}, rack))
for name in ('exit_sign', 'office_chair', 'filing_cabinet', 'server_rack'): building(name, {f'facing={f}': model(name, q) for f, q in FACING.items()})
building('old_computer', {f'facing={f},lit={lit},tape={tape}': model('old_computer' + ('_tape' if tape else on), q) for f, q in FACING.items() for lit, on in (('false', ''), ('true', '_on')) for tape in range(4)})
write('models/block/leaking_ceiling', ceiling('leaking_ceiling'))
write('blockstates/leaking_ceiling', {'variants': {'': {'model': 'backrooms:block/leaking_ceiling'}}})
write('models/block/flashlight_glow', {'textures': {'particle': 'minecraft:block/glass'}})
write('blockstates/flashlight_glow', {'variants': {'': {'model': 'backrooms:block/flashlight_glow'}}})

# ---------- every text a player can read ----------
write('lang/en_us', {
    'itemGroup.backrooms': 'Backrooms',
    'item.backrooms.flashlight': 'Flashlight', 'item.backrooms.battery': 'Battery', 'item.backrooms.chalk': 'Chalk', 'item.backrooms.almond_water': 'Almond Water',
    'item.backrooms.cassette': 'Cassette', 'item.backrooms.cassette.numbered': 'Cassette (Tape %s)',
    'item.backrooms.ines_compass': "Ines's Compass",
    'block.backrooms.chalk_mark': 'Chalk Mark', 'block.backrooms.wing_beacon': 'Beacon', 'block.backrooms.signal_lamp': 'Signal Lamp',
    'block.backrooms.leaking_ceiling': 'Leaking Ceiling', 'block.backrooms.flashlight_glow': 'Flashlight Glow',
    'block.backrooms.wallpaper': 'Wallpaper', 'block.backrooms.torn_wallpaper': 'Torn Wallpaper', 'block.backrooms.damp_wallpaper': 'Damp Wallpaper', 'block.backrooms.wallpaper_skirting': 'Wallpaper with Skirting Board',
    'block.backrooms.wallpaper_outlet': 'Wallpaper with Power Outlet', 'block.backrooms.plaster': 'Plaster', 'block.backrooms.plaster_skirting': 'Plaster with Skirting Board', 'block.backrooms.office_carpet': 'Office Carpet',
    'block.backrooms.worn_office_carpet': 'Worn Office Carpet', 'block.backrooms.damp_office_carpet': 'Damp Office Carpet', 'block.backrooms.ceiling_tile': 'Ceiling Tile', 'block.backrooms.old_ceiling_tile': 'Old Ceiling Tile',
    'block.backrooms.stained_ceiling_tile': 'Stained Ceiling Tile', 'block.backrooms.ceiling_vent': 'Ceiling Vent', 'block.backrooms.fluorescent_light': 'Fluorescent Light', 'block.backrooms.faulty_light': 'Faulty Light',
    'block.backrooms.cold_light': 'Cold Light', 'block.backrooms.exit_sign': 'Exit Sign', 'block.backrooms.office_chair': 'Office Chair', 'block.backrooms.office_table': 'Office Table',
    'block.backrooms.filing_cabinet': 'Filing Cabinet', 'block.backrooms.cubicle_wall': 'Cubicle Wall', 'block.backrooms.server_rack': 'Server Rack', 'block.backrooms.old_computer': 'Old Computer',
    'entity.backrooms.corpse': 'Body', 'entity.backrooms.steve': 'Steve',
    'beacon.backrooms.red': 'RED', 'beacon.backrooms.yellow': 'YELLOW', 'beacon.backrooms.green': 'GREEN', 'beacon.backrooms.blue': 'BLUE',
    'container.backrooms.pockets': "%s's Pockets", 'container.backrooms.nobody': 'Pockets',
    'message.backrooms.enter': 'You slipped through the floor...',
    'message.backrooms.battery': 'Battery %s', 'message.backrooms.battery_empty': 'Battery empty',
    'message.backrooms.next_level': 'LEVEL 1', 'message.backrooms.next_level.subtitle': 'This level is not built yet.',
    'message.backrooms.beacon.burning': 'It is already burning. The glass is warm.',
    'message.backrooms.beacon.no_power': 'No power. There is a slot in the base, about the size of a battery.',
    'message.backrooms.beacon.dead': 'Cold and dusty. This one has been dead for years.',
    'message.backrooms.beacon.lit': '%s lit the %s beacon. (%s/4)',
    'message.backrooms.closer': 'Somewhere behind you, somebody takes one step closer.',
    'message.backrooms.all_lit': 'All four beacons are burning. In the Reception, behind the desk, a door is open.',
    'message.backrooms.reset': 'The beacons went out. The rooms have moved.',
    'message.backrooms.body.nobody': 'You search the body. No name. No papers.',
    'message.backrooms.body.explorer': 'You search the body. The name tag says %s, %s.',
    'message.backrooms.body.copy': 'You search the body. In a pocket: a torn copy of a journal. %s wrote it.',
    'message.backrooms.body.camera': 'The camera is still on, its red light blinking. There is a cassette inside.',
    'commands.backrooms.not_inside': 'This only works inside the Backrooms.',
    'commands.backrooms.not_started': 'Nobody has entered the Backrooms yet, so nothing has a place.',
    'commands.backrooms.map.reception': 'Reception: the bell is at %s %s',
    'commands.backrooms.map.beacon': '%s beacon: %s %s (%s wing, %s paces, then %s, %s paces): %s',
    'gamerule.backrooms.portal_density': 'Backrooms portal density',
    'gamerule.backrooms.portal_density.description': 'How many of every 100 blocks of Overworld floor drop you into the Backrooms. 0 turns the portals off.',
    'subtitles.backrooms.phone.ring': 'A phone rings', 'subtitles.backrooms.wall.knock': 'Knocking in the wall',
    'subtitles.backrooms.step.carpet': 'Footsteps', 'subtitles.backrooms.deep.drone': 'Something far away', 'subtitles.backrooms.tape': 'Screams on a cassette'})
print('models and texts written')
