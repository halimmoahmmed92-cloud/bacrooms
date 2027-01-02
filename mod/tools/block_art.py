"""Draws the textures of the building blocks: wallpaper, carpet, ceiling, lights, furniture.

From the mod folder:  python -B tools/block_art.py   (needs Pillow). tools/blocks.py makes the blocks out of them.
Everything is 16 x 16 and tiles with itself. Seeds are fixed, so the same script always draws the same pictures.
"""
import math, os, random
from PIL import Image

OUT = 'src/main/resources/assets/backrooms/textures/block'
os.makedirs(OUT, exist_ok=True)
R = range

def clamp(v): return max(0, min(255, int(round(v))))
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in R(3))
def scale(c, k): return tuple(v * k for v in c)
def new(colour, grain, seed):
    """A plain surface with a little grain. A picture is a dict of (x, y) -> colour until it is saved."""
    rnd = random.Random(seed); p = {}
    for y in R(16):
        for x in R(16): n = rnd.uniform(-grain, grain); p[x, y] = tuple(v + n for v in colour)
    return p
def rect(p, x0, y0, x1, y1, colour):
    for x in R(x0, x1 + 1):
        for y in R(y0, y1 + 1): p[x, y] = colour
def tint(p, x, y, colour, t):
    if (x, y) in p: p[x, y] = mix(p[x, y], colour, t)
def save(name, p):
    im = Image.new('RGBA', (16, 16))
    for (x, y), c in p.items(): im.putpixel((x, y), tuple(clamp(v) for v in c[:3]) + (255,))
    im.save(f'{OUT}/{name}.png')

# ---------- walls ----------
PAPER, LINE, MOTIF, SHINE = (203, 184, 99), (184, 164, 82), (179, 158, 77), (212, 195, 113)
RAIL, RAIL_TOP, RAIL_LOW = (168, 149, 104), (203, 186, 139), (104, 88, 56)
PLASTER_BEHIND, STAIN, RUST = (158, 149, 128), (122, 92, 42), (104, 74, 32)
def paper(seed=1):   # thin stripes every 8 pixels, and between them a column of small arrows
    p = new(PAPER, 2.5, seed)
    for y in R(16):
        for x in (0, 8): p[x, y] = mix(p[x, y], LINE, .9)
        for x in (1, 9): p[x, y] = mix(p[x, y], SHINE, .7)
    for cx in (4, 12):
        for top in (1, 9):
            for dx, dy in ((0, 0), (-1, 1), (1, 1), (-2, 2), (2, 2), (0, 4)): p[cx + dx, top + dy] = mix(p[cx + dx, top + dy], MOTIF, .85)
    return p
def skirting(p):   # a painted board along the floor
    for x in R(16):
        p[x, 10] = mix(p[x, 10], RAIL_LOW, .35)
        p[x, 11] = RAIL_TOP
        for y in R(12, 15): p[x, y] = mix(RAIL, p[x, y], .12)
        p[x, 15] = RAIL_LOW
    return p
def old(p, seed, strength=.16):   # faint uneven yellowing
    rnd = random.Random(seed)
    for _ in R(3):
        cx, cy, r = rnd.uniform(3, 13), rnd.uniform(3, 13), rnd.uniform(2.5, 5)
        for x in R(16):
            for y in R(16):
                d = math.hypot(x - cx, (y - cy) * .7) / r
                if d < 1: tint(p, x, y, STAIN, strength * (1 - d * d))
    return p
save('wallpaper', paper())
save('wallpaper_aged', old(paper(2), 5, .10)); save('wallpaper_aged_2', old(paper(8), 12, .11))
p = paper(3)   # two scratches
for i in R(6): tint(p, 5 + i // 2, 4 + i, SHINE, .8); tint(p, 11 + i // 3, 7 + i, LINE, .8)
save('wallpaper_scratched', p)
save('wallpaper_skirting', skirting(paper()))

rnd = random.Random(21); p = paper(4)   # water came through the ceiling and ran down
length = [9 + 4 * math.sin(x * .9 + 1) + rnd.uniform(-2.5, 2.5) for x in R(16)]
for x in R(16):
    for y in R(16):
        t = y / max(3, length[x])
        if t < 1: tint(p, x, y, STAIN, .62 - .34 * t)
        elif t < 1.16: tint(p, x, y, RUST, .55)
save('damp_wallpaper', p)

p = paper(6); rnd = random.Random(9)   # a strip came off and hangs
edge = {y: (4 + round(1.4 * math.sin(y * 1.1)), 11 + round(1.5 * math.cos(y * .9))) for y in R(2, 13)}
for y, (a, b) in edge.items():
    for x in R(a, b + 1): n = rnd.uniform(-7, 7); p[x, y] = tuple(v + n for v in PLASTER_BEHIND)
    p[a, y] = scale(LINE, .72); p[b, y] = scale(SHINE, 1.06)
for x in R(edge[2][0], edge[2][1] + 1): p[x, 2] = scale(LINE, .66)
for y, a, b in ((11, 5, 10), (12, 5, 11), (13, 6, 11), (14, 7, 10)):
    for x in R(a, b + 1): p[x, y] = mix((226, 214, 170), (196, 180, 128), (x - a) / 6)
for x in R(6, 11): p[x, 15] = scale(p[x, 15], .72)
save('torn_wallpaper', p)

p = skirting(paper())   # a socket that leads nowhere
rect(p, 6, 2, 10, 8, (224, 216, 192)); rect(p, 6, 8, 10, 8, (176, 166, 138)); rect(p, 10, 3, 10, 8, (190, 181, 154))
for y in (3, 6): p[7, y] = p[9, y] = (52, 46, 38)
for y in (4, 7): p[8, y] = (78, 70, 58)
save('wallpaper_outlet', p)

def plaster(seed):
    p = new((193, 181, 138), 4, seed); rnd = random.Random(seed + 50)
    for _ in R(14): tint(p, rnd.randrange(16), rnd.randrange(16), (160, 147, 106), .6)
    for _ in R(8): tint(p, rnd.randrange(16), rnd.randrange(16), (214, 204, 166), .7)
    return p
save('plaster', plaster(1))
p = plaster(2); x = 9   # a crack
for y in R(1, 13): x += random.Random(y * 7).choice((-1, 0, 0, 1)); tint(p, x, y, (112, 100, 70), .75); tint(p, x + 1, y, (214, 204, 166), .4)
save('plaster_cracked', p)
save('plaster_skirting', skirting(plaster(3)))

# ---------- floor: short, flattened carpet ----------
def carpet(colour, grain, seed, loops=.12):
    p = new(colour, grain, seed)
    for x in R(16):
        for y in R(16):
            k = (x + 2 * y) % 4   # rows of loops, slightly slanted
            p[x, y] = scale(p[x, y], 1 + (loops if k == 0 else -loops * .6 if k == 2 else 0))
    return p
save('office_carpet', carpet((151, 132, 84), 9, 1))
save('office_carpet_2', carpet((148, 129, 82), 10, 2))
p = carpet((160, 143, 98), 7, 3, .05)
save('worn_office_carpet', p)
p = carpet((92, 76, 44), 7, 4, .10); rnd = random.Random(4)
for _ in R(9): tint(p, rnd.randrange(16), rnd.randrange(16), (168, 160, 128), .45)   # wet and shining
save('damp_office_carpet', p)

# ---------- ceiling: mineral tiles in a metal grid ----------
TILE, GRID_LIGHT, GRID_DARK, HOLE = (205, 198, 170), (222, 217, 196), (158, 151, 126), (168, 161, 134)
def tile(seed, colour=TILE, holes=26):
    p = new(colour, 2.5, seed); rnd = random.Random(seed + 9); k = colour[0] / TILE[0]
    for _ in R(holes): x, y = rnd.randrange(2, 14), rnd.randrange(2, 14); p[x, y] = scale(HOLE, k)
    for _ in R(holes // 4): x, y = rnd.randrange(2, 14), rnd.randrange(2, 14); p[x, y] = scale(HOLE, k * .84)
    for i in R(16):
        p[i, 0] = p[0, i] = scale(GRID_LIGHT, k); p[i, 15] = p[15, i] = scale(GRID_DARK, k)
    for i in R(1, 15): p[i, 1] = scale(p[i, 1], .93); p[1, i] = scale(p[1, i], .93)
    return p
def ring(p, cx, cy, r, strength, seed):
    rnd = random.Random(seed); wob = [rnd.uniform(-.9, .9) for _ in R(8)]
    for x in R(1, 15):
        for y in R(1, 15):
            a = math.atan2(y - cy, x - cx); rr = r + wob[int((a + math.pi) / math.tau * 7.99)]; d = math.hypot(x - cx, y - cy)
            if d < rr - 1: tint(p, x, y, STAIN, strength * .5)
            elif d < rr + .3: tint(p, x, y, RUST, strength)
    return p
save('ceiling_tile', tile(1)); save('ceiling_tile_2', tile(2))
save('old_ceiling_tile', old(tile(3, (176, 163, 122)), 3, .22))
save('stained_ceiling_tile', ring(ring(tile(4), 8, 7.5, 5.2, .55, 1), 6.5, 9, 2.6, .45, 2))
p = ring(tile(5, (150, 132, 92), 12), 8, 8, 6, .75, 3)
for x in R(5, 11):
    for y in R(5, 11):
        if math.hypot(x - 7.6, y - 7.8) < 3: p[x, y] = mix((38, 32, 24), (64, 54, 36), math.hypot(x - 7.6, y - 7.8) / 3)
save('leaking_ceiling', p)
p = tile(6, TILE, 0)
rect(p, 2, 2, 13, 13, (126, 124, 112))
for y in R(3, 13): rect(p, 3, y, 12, y, (176, 173, 158) if y % 3 == 0 else (92, 90, 80) if y % 3 == 1 else (34, 32, 28))
save('ceiling_vent', p)

def panel(base, tube, ends=None, frame=1.0):
    """A light set in the grid: two tubes behind ribbed plastic. Two of them side by side make one long lamp."""
    p = {}
    for x in R(16):
        for y in R(16):
            c = scale(base, .965 if x % 2 else 1.0); glow = max(0, 1 - min(abs(y - 4.5), abs(y - 10.5)) / 2.2)
            p[x, y] = mix(c, tube, glow)
    if ends:
        for y in (3, 4, 5, 6, 9, 10, 11, 12):
            for x, t in ((1, .8), (2, .6), (3, .3), (14, .8), (13, .6), (12, .3)): tint(p, x, y, ends, t)
    for i in R(16): p[i, 0] = scale(GRID_LIGHT, frame); p[i, 15] = scale(GRID_DARK, frame)
    return p
save('fluorescent_light_on', panel((250, 240, 196), (255, 254, 238)))
save('fluorescent_light', panel((132, 128, 112), (150, 146, 130), (58, 52, 44), .8))
save('faulty_light_on', panel((226, 208, 150), (250, 238, 196), (120, 84, 40), .95))
save('faulty_light', panel((118, 112, 94), (134, 128, 108), (44, 36, 28), .8))
save('cold_light', panel((214, 232, 240), (250, 255, 255)))

# ---------- exit sign ----------
p = {(x, y): (22, 104, 56) for x in R(16) for y in R(16)}
letters = {'E': ('111', '1  ', '11 ', '1  ', '111'), 'X': ('1 1', '1 1', ' 1 ', '1 1', '1 1'), 'I': ('1',) * 5, 'T': ('111', ' 1 ', ' 1 ', ' 1 ', ' 1 ')}
x = 1
for l in 'EXIT':
    for dy, row in enumerate(letters[l]):
        for dx, on in enumerate(row):
            if on == '1': p[x + dx, 1 + dy] = (236, 255, 238)
    x += len(letters[l][0]) + 1
rect(p, 0, 8, 15, 15, (58, 60, 58))
save('exit_sign', p)

# ---------- furniture ----------
p = new((88, 98, 92), 7, 1)   # worn grey-green fabric, and below it painted metal
for x in R(16):
    for y in R(12): p[x, y] = scale(p[x, y], 1.06 if (x + y) % 2 else .95)
for x, y in ((3, 4), (4, 4), (4, 5), (9, 7), (10, 7)): p[x, y] = (118, 122, 106)
rect(p, 0, 12, 15, 15, (62, 62, 64)); rect(p, 0, 12, 15, 12, (92, 92, 94))
save('office_chair', p)
p = new((151, 119, 76), 3, 2)   # fake wood
for y in R(16):
    for x in R(16): p[x, y] = scale(p[x, y], 1 + .05 * math.sin(y * 1.7 + .5 * math.sin(x * .39)) - (.07 if y in (3, 9, 14) else 0))
save('office_table', p)
p = new((112, 88, 55), 3, 3); rect(p, 0, 2, 15, 15, (70, 70, 72)); rect(p, 0, 2, 0, 15, (96, 96, 98))
save('office_table_side', p)
def metal(seed, k=1): return new(scale((138, 136, 118), k), 2.5, seed)
p = metal(1)   # two drawers
for top in (0, 8):
    for i in R(1, 15): p[i, top + 1] = scale((138, 136, 118), 1.2); p[i, top + 7] = scale((138, 136, 118), .55)
    for i in R(1, 8): p[1, top + i] = scale((138, 136, 118), 1.12); p[14, top + i] = scale((138, 136, 118), .7)
    rect(p, 6, top + 5, 9, top + 5, (70, 68, 60)); rect(p, 6, top + 4, 9, top + 4, (196, 194, 180))
    rect(p, 6, top + 2, 9, top + 2, (226, 218, 190))
save('filing_cabinet_front', p)
p = metal(2, .88)
for i in R(16): p[i, 0] = scale(p[i, 0], 1.15); p[i, 15] = scale(p[i, 15], .7)
tint(p, 4, 9, RUST, .5); tint(p, 4, 10, RUST, .6); tint(p, 5, 10, RUST, .4)
save('filing_cabinet_side', p)
CASE = (190, 180, 148)
p = new(CASE, 3, 5); rect(p, 0, 0, 15, 0, scale(CASE, 1.1)); rect(p, 0, 11, 15, 15, scale(CASE, .8))   # case, and keys at the bottom
for x in R(1, 15, 2): p[x, 12] = p[x, 14] = (226, 220, 198)
save('old_computer', p)
def screen(on):
    p = new(CASE, 2, 6); rect(p, 1, 1, 10, 8, scale(CASE, .6)); rect(p, 2, 2, 9, 7, (16, 34, 22) if on else (26, 30, 28))
    if on:
        for y, a, b in ((2, 2, 6), (3, 2, 4), (4, 2, 8), (6, 2, 3)):
            for x in R(a, b + 1): p[x, y] = (112, 232, 138)
        p[5, 6] = (200, 255, 210)
    else: p[3, 3] = p[4, 3] = p[3, 4] = (62, 70, 66)
    p[10, 9] = (120, 230, 120) if on else (90, 60, 50)
    return p
save('old_computer_screen', screen(False)); save('old_computer_screen_on', screen(True))
# a cassette is playing: snow, a torn picture of something, and a red dot
def snow(i):
    p = screen(True); rnd = random.Random(500 + i)
    for y in R(2, 8):
        for x in R(2, 10): v = rnd.choice((18, 40, 84, 150, 205)); p[x, y] = (v, v, int(v * 1.05))
    tear = 2 + (i * 5) % 6
    for x in R(2, 10): p[x, tear] = (226, 230, 232) if rnd.random() < .7 else (60, 62, 70)
    if i % 4 == 3:   # for one frame in four, two eyes
        for y in R(3, 7):
            for x in R(3, 9): p[x, y] = (12, 12, 16)
        p[4, 4] = p[7, 4] = (244, 244, 250)
    p[9, 2] = (238, 44, 36) if i % 4 < 2 else (70, 20, 20)
    return p
strip = Image.new('RGBA', (16, 16 * 8))
for i in R(8):
    for (x, y), c in snow(i).items(): strip.putpixel((x, y + 16 * i), tuple(clamp(v) for v in c[:3]) + (255,))
strip.save(f'{OUT}/old_computer_screen_tape.png')
with open(f'{OUT}/old_computer_screen_tape.png.mcmeta', 'w', encoding='utf-8', newline='\n') as f: f.write('{\n  "animation": {\n    "frametime": 3\n  }\n}\n')
p = new((132, 130, 120), 5, 7)   # the low walls between desks: fabric on a frame
for x in R(16):
    for y in R(16): p[x, y] = scale(p[x, y], 1.05 if (x // 2 + y) % 2 else .96)
for y in R(16): p[0, y] = scale(p[0, y], 1.16); p[15, y] = scale(p[15, y], .74)
for x, y in ((6, 9), (7, 9), (7, 10), (11, 4)): p[x, y] = scale(p[x, y], .86)
save('cubicle_wall', p)
save('cubicle_wall_top', new((92, 90, 84), 3, 8))

# ---------- a rack of servers: its lamps never stop ----------
def rack(lamps):
    p = new((34, 35, 38), 2, 9); rnd = random.Random(31)
    for top in (1, 6, 11):
        rect(p, 1, top, 14, top + 3, (48, 50, 54)); rect(p, 1, top, 14, top, (72, 74, 80)); rect(p, 1, top + 4, 14, top + 4, (16, 16, 18))
        for x in R(2, 9): p[x, top + 2] = (24, 25, 28) if x % 2 else (58, 60, 64)
        for i, x in enumerate((10, 11, 12, 13)):
            colour = ((96, 240, 128), (96, 240, 128), (255, 186, 72), (96, 190, 255))[rnd.randrange(4)]
            p[x, top + 1 + i % 2] = colour if lamps is None or lamps.random() < .6 else scale(colour, .22)
    return p
frames = [rack(random.Random(100 + i)) for i in R(6)]
strip = {(x, y + 16 * i): c for i, f in enumerate(frames) for (x, y), c in f.items()}
im = Image.new('RGBA', (16, 16 * len(frames)))
for at, c in strip.items(): im.putpixel(at, tuple(clamp(v) for v in c[:3]) + (255,))
im.save(f'{OUT}/server_rack_front.png')
with open(f'{OUT}/server_rack_front.png.mcmeta', 'w', encoding='utf-8', newline='\n') as f: f.write('{\n  "animation": {\n    "frametime": 7\n  }\n}\n')
p = new((40, 41, 44), 2, 10)
for y in R(3, 13, 2): rect(p, 4, y, 11, y, (22, 22, 24))
for i in R(16): p[0, i] = p[i, 0] = (58, 60, 64); p[15, i] = p[i, 15] = (20, 20, 22)
save('server_rack_side', p)
print('block textures drawn:', len([f for f in os.listdir(OUT)]))
