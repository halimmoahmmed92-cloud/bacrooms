"""Draws the textures of the items, the beacons and Steve (tools/block_art.py draws the building blocks). From the mod folder:  python -B tools/art.py   (needs Pillow)"""
import os, random, shutil
from PIL import Image, ImageDraw

T = 'src/main/resources/assets/backrooms/textures'
def save(im, path):
    os.makedirs(os.path.dirname(f'{T}/{path}'), exist_ok=True); im.save(f'{T}/{path}.png')

# ---------- items carried over from version 8 ----------
os.makedirs(T + '/item', exist_ok=True)
for name in ('battery', 'chalk', 'flashlight'): shutil.copy(f'../resourcepack/assets/backrooms/textures/item/{name}.png', f'{T}/item/{name}.png')

# the same flashlight with its lamp burning
im = Image.open(f'{T}/item/flashlight.png').convert('RGBA'); d = ImageDraw.Draw(im)
d.line((11, 2, 13, 4), fill=(255, 255, 235, 255), width=2); d.line((12, 1, 14, 3), fill=(255, 246, 180, 255)); d.point((14, 1), fill=(255, 250, 210, 255))
save(im, 'item/flashlight_on')

# almond water: a small plastic bottle with a cream label
im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im)
d.rectangle((6, 1, 9, 2), fill=(214, 84, 60, 255)); d.line((6, 2, 9, 2), fill=(166, 58, 42, 255))
d.rectangle((6, 3, 9, 3), fill=(206, 226, 232, 255))
d.rectangle((5, 4, 10, 14), fill=(196, 220, 228, 255)); d.rectangle((4, 6, 11, 13), fill=(196, 220, 228, 255))
d.rectangle((4, 7, 11, 11), fill=(244, 232, 204, 255)); d.line((4, 11, 11, 11), fill=(222, 204, 168, 255))
d.ellipse((6, 8, 9, 10), fill=(190, 138, 86, 255)); d.point((7, 8), fill=(218, 172, 120, 255))
d.line((4, 6, 4, 6), fill=(228, 242, 246, 255)); d.line((5, 5, 5, 6), fill=(236, 248, 250, 255)); d.line((11, 12, 11, 13), fill=(160, 188, 198, 255)); d.line((5, 14, 10, 14), fill=(160, 188, 198, 255))
save(im, 'item/almond_water')

# a small video cassette: dark shell, paper label, two reels behind a window
im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im)
d.rectangle((1, 3, 14, 12), fill=(38, 38, 44, 255)); d.line((1, 3, 14, 3), fill=(74, 74, 84, 255)); d.line((1, 4, 1, 12), fill=(58, 58, 66, 255)); d.line((1, 12, 14, 12), fill=(20, 20, 24, 255)); d.line((14, 4, 14, 12), fill=(24, 24, 28, 255))
d.rectangle((3, 4, 12, 6), fill=(226, 218, 196, 255)); d.line((4, 5, 10, 5), fill=(150, 48, 40, 255)); d.point((12, 6), fill=(196, 186, 160, 255))
d.rectangle((3, 8, 12, 10), fill=(16, 16, 20, 255))
for x in (4, 10): d.rectangle((x, 8, x + 1, 10), fill=(206, 206, 210, 255)); d.point((x, 9), fill=(120, 120, 128, 255))
d.line((6, 9, 8, 9), fill=(84, 52, 38, 255))
save(im, 'item/cassette')

# ---------- chalk marks: an uneven arrow, straight and diagonal ----------
CHALK = (238, 238, 230, 235); FAINT = (238, 238, 230, 90)
im = Image.open('../resourcepack/assets/backrooms/textures/item/chalk_arrow.png').convert('RGBA'); save(im, 'block/chalk_mark')
im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im)   # points to the top right corner
for a, b in (((3, 13), (12, 4)), ((3, 12), (11, 4)), ((6, 3), (12, 3)), ((7, 4), (12, 4)), ((12, 4), (12, 9)), ((11, 5), (11, 9))): d.line((*a, *b), fill=CHALK)
for p in ((5, 11), (8, 7), (9, 4), (12, 8), (3, 13)): d.point(p, fill=FAINT)
save(im, 'block/chalk_mark_diagonal')

# ---------- beacon base: dark bricks with a battery slot ----------
def speckle(im, box, colour, spread, rnd):
    for x in range(box[0], box[2] + 1):
        for y in range(box[1], box[3] + 1):
            n = rnd.randint(-spread, spread); im.putpixel((x, y), tuple(max(0, min(255, c + n)) for c in colour) + (255,))
rnd = random.Random(8)
def bricks():
    im = Image.new('RGBA', (16, 16)); speckle(im, (0, 0, 15, 15), (48, 42, 50), 5, rnd); d = ImageDraw.Draw(im)
    for y in (0, 5, 10, 15): d.line((0, y, 15, y), fill=(30, 26, 33, 255))
    for x, y in ((4, 1), (12, 1), (8, 6), (0, 6), (4, 11), (12, 11)): d.line((x, y, x, y + 3), fill=(30, 26, 33, 255))
    return im
save(bricks(), 'block/wing_beacon_base')
im = bricks(); d = ImageDraw.Draw(im)
d.rectangle((4, 3, 11, 12), fill=(96, 98, 108, 255)); d.rectangle((5, 4, 10, 11), fill=(24, 24, 28, 255))
d.line((4, 3, 11, 3), fill=(140, 144, 154, 255)); d.line((4, 12, 11, 12), fill=(66, 68, 76, 255))
d.rectangle((6, 4, 9, 4), fill=(178, 140, 60, 255)); d.rectangle((6, 11, 9, 11), fill=(150, 152, 160, 255))
d.point((7, 7), fill=(60, 60, 68, 255)); d.point((8, 8), fill=(60, 60, 68, 255))
save(im, 'block/wing_beacon_slot')

# ---------- the camcorder around an explorer's neck, and its red light ----------
rnd = random.Random(12); im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
speckle(im, (0, 0, 17, 8), (52, 53, 58), 4, rnd)                       # body, 4 x 4 x 5
d.line((5, 0, 8, 0), fill=(84, 86, 92, 255)); d.rectangle((5, 5, 8, 8), fill=(44, 45, 50, 255)); d.line((1, 7, 4, 7), fill=(150, 152, 158, 255)); d.line((10, 7, 12, 7), fill=(150, 152, 158, 255))
d.point((5, 5), fill=(122, 26, 22, 255))
d.rectangle((18, 0, 25, 3), fill=(30, 30, 34, 255)); d.rectangle((20, 2, 21, 3), fill=(46, 62, 96, 255)); d.point((20, 2), fill=(150, 176, 214, 255))   # lens, 2 x 2 x 2
d.rectangle((0, 9, 7, 14), fill=(64, 65, 70, 255)); d.rectangle((4, 12, 6, 14), fill=(28, 34, 40, 255))   # the little screen folded out, 1 x 3 x 3
d.rectangle((8, 9, 9, 15), fill=(26, 24, 24, 255))                     # strap
save(im, 'entity/camcorder')
im = Image.new('RGBA', (32, 32)); im.putpixel((5, 5), (255, 40, 30, 255)); save(im, 'entity/camcorder_light')

# ---------- Steve's eyes: two white marks that glow ----------
im = Image.new('RGBA', (64, 64))
for x in (9, 10, 13, 14): im.putpixel((x, 12), (255, 255, 255, 255))
save(im, 'entity/steve_eyes')

# ---------- dead explorers: bone, worn clothes, boots. Layout of a normal player skin ----------
def box_faces(u, v, w, h, dp):   # the six faces of one body part in the skin layout
    return {'top': (u + dp, v, u + dp + w - 1, v + dp - 1), 'bottom': (u + dp + w, v, u + dp + 2 * w - 1, v + dp - 1),
            'right': (u, v + dp, u + dp - 1, v + dp + h - 1), 'front': (u + dp, v + dp, u + dp + w - 1, v + dp + h - 1),
            'left': (u + dp + w, v + dp, u + 2 * dp + w - 1, v + dp + h - 1), 'back': (u + 2 * dp + w, v + dp, u + 2 * dp + 2 * w - 1, v + dp + h - 1)}
BONE = (196, 190, 170)
def shade(c, k): return tuple(max(0, min(255, int(x * k))) for x in c)
def explorer(name, boots, legs, chest, seed):
    rnd = random.Random(seed); im = Image.new('RGBA', (64, 64))
    def part(u, v, w, h, dp, rows):   # rows: height -> colour, from the top
        for side, b in box_faces(u, v, w, h, dp).items():
            k = {'top': 1.08, 'bottom': .6, 'right': .86, 'left': .86, 'front': 1, 'back': .92}[side]
            if side in ('top', 'bottom'): speckle(im, b, shade(rows(0 if side == 'top' else h - 1), k), 7, rnd)
            else:
                for y in range(h): speckle(im, (b[0], b[1] + y, b[2], b[1] + y), shade(rows(y), k), 7, rnd)
    ragged = [rnd.randint(-1, 1) for _ in range(4)]
    part(0, 0, 8, 8, 8, lambda y: BONE)
    part(16, 16, 8, 12, 4, lambda y: chest if y < 11 else shade((70, 52, 36), 1))
    for u, v in ((40, 16), (32, 48)): part(u, v, 4, 12, 4, lambda y: chest if y < 8 + ragged[0] else BONE)
    for u, v in ((0, 16), (16, 48)): part(u, v, 4, 12, 4, lambda y: legs if y < 9 else boots)
    d = ImageDraw.Draw(im)
    dark = (28, 24, 22, 255)   # the face: sockets, nose, teeth
    d.rectangle((9, 11, 10, 12), fill=dark); d.rectangle((13, 11, 14, 12), fill=dark); d.rectangle((11, 13, 12, 13), fill=(60, 52, 46, 255))
    d.line((9, 15, 14, 15), fill=(92, 84, 72, 255))
    for x in (10, 12, 14): d.point((x, 15), fill=(222, 216, 196, 255))
    for _ in range(3): x, y = rnd.randint(8, 15), rnd.randint(8, 10); d.point((x, y), fill=(150, 142, 122, 255))
    d.line((23, 20, 24, 20), fill=shade(chest, .6) + (255,)); d.line((23, 21, 23, 30), fill=shade(chest, .72) + (255,))   # collar and buttons
    for y in (22, 25, 28): d.point((24, y), fill=(168, 160, 140, 255))
    x0 = rnd.randint(20, 24)   # an old stain, and ribs through a tear
    for _ in range(16): d.point((x0 + rnd.randint(0, 3), 24 + rnd.randint(0, 5)), fill=(64, 30, 24, 255))
    tx = 20 if x0 > 22 else 25
    for y in (22, 24): d.line((tx, y, tx + 1, y), fill=shade(BONE, .8) + (255,)); d.line((tx, y + 1, tx + 1, y + 1), fill=dark)
    d.point((23, 31), fill=(176, 150, 84, 255)); d.point((24, 31), fill=(176, 150, 84, 255))   # belt buckle
    save(im, 'entity/explorer_' + name)
explorer('0', (58, 46, 34), (47, 59, 74), (122, 106, 58), 1)
explorer('1', (30, 30, 30), (74, 66, 56), (107, 47, 42), 2)
explorer('2', (43, 43, 43), (57, 66, 74), (80, 86, 63), 3)
explorer('3', (58, 46, 34), (59, 59, 70), (138, 123, 85), 4)
print('textures drawn')

# ---------- the lamps above the Reception desk ----------
def lamp(colour, lit):
    im = Image.new('RGBA', (16, 16), (52, 52, 56, 255))
    for x in range(16):
        for y in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            if edge == 0: c = (70, 70, 74) if x == 0 or y == 0 else (38, 38, 42)
            elif edge == 1: c = (44, 44, 48)
            else:
                d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5 / 8          # brighter in the middle
                k = (1.0 - 0.45 * d) if lit else 0.20 + 0.05 * (x + y < 12)
                glow = max(0, 0.75 - 1.5 * d) if lit else 0
                c = tuple(int(min(255, v * k + (255 - v * k) * glow)) for v in colour)
            im.putpixel((x, y), c + (255,))
    return im

for name, colour in {'red': (255, 50, 40), 'yellow': (255, 214, 50), 'green': (60, 230, 70), 'blue': (60, 110, 255)}.items():
    lamp(colour, True).save(f'{T}/block/signal_lamp_{name}_on.png')
    lamp(colour, False).save(f'{T}/block/signal_lamp_{name}.png')
