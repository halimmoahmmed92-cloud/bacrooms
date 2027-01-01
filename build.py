import json, os, gzip, struct, zipfile, shutil, subprocess, glob, builtins
import journals
DP='datapack'; RP='resourcepack'
# keep the sounds of the last build: they are reused when ffmpeg or table.mp3 is not there
OLD_SOUNDS={os.path.basename(f):builtins.open(f,'rb').read() for f in glob.glob(RP+'/assets/backrooms/sounds/*.ogg')}
def sound(cmd):
    src=cmd[cmd.index('-i')+1]; name=os.path.basename(cmd[-1])
    if shutil.which('ffmpeg') and (src.startswith('aevalsrc') or os.path.exists(src)): return subprocess.run(cmd,check=True)
    assert name in OLD_SOUNDS, f'{name}: needs ffmpeg'+('' if src.startswith('aevalsrc') else f' and {src}')
    builtins.open(cmd[-1],'wb').write(OLD_SOUNDS[name]); print('kept the existing',name)
def open(p,m='r'):   # same files on Windows and Linux
    return builtins.open(p,m,encoding='utf-8',newline='\n')
shutil.rmtree(DP,True); shutil.rmtree(RP,True)
def put(p,c):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w').write(c if isinstance(c,str) else json.dumps(c,indent=2))
NS=DP+'/data/backrooms'
def fn(n,s): put(f'{NS}/function/{n}.mcfunction',s.strip()+'\n')
def j(p,o): put(f'{NS}/{p}.json',o)
put(DP+'/pack.mcmeta',{"pack":{"pack_format":61,"description":"Backrooms Mode (1.21.4)"}})
put(DP+'/data/minecraft/tags/function/load.json',{"values":["backrooms:load"]})
put(DP+'/data/minecraft/tags/function/tick.json',{"values":["backrooms:tick"]})

# ---------- functions ----------
fn('load','''
scoreboard objectives add br.cfg dummy
scoreboard objectives add br.m dummy
scoreboard objectives add br.x dummy
scoreboard objectives add br.z dummy
scoreboard objectives add br.lx dummy
scoreboard objectives add br.lz dummy
scoreboard objectives add br.ox dummy
scoreboard objectives add br.oy dummy
scoreboard objectives add br.oz dummy
scoreboard objectives add br.cd dummy
scoreboard objectives add br.leave trigger
# portals per 10x10 cell (0-100). Only set if not already chosen.
execute unless score #density br.cfg matches 0.. run scoreboard players set #density br.cfg 10
execute unless score #seed br.cfg matches 1.. store result score #seed br.cfg run random value 1..2000000000
scoreboard players set #10 br.m 10
scoreboard players set #mx br.m 73856093
scoreboard players set #mz br.m 19349663
scoreboard players set #mh br.m 1103515245
scoreboard players set #add br.m 12345
scoreboard players set #65536 br.m 65536
tellraw @a {"text":"[Backrooms v5] datapack loaded","color":"yellow"}
function backrooms:fx/setup
''')
fn('tick','''
execute as @a[gamemode=!spectator] at @s run function backrooms:player/tick
''')
fn('player/tick','''
scoreboard players remove @s[scores={br.cd=1..}] br.cd 1
scoreboard players enable @s br.leave
execute if score @s br.leave matches 1.. run function backrooms:player/leave
execute if dimension minecraft:overworld if predicate backrooms:on_ground unless score @s br.cd matches 1.. run function backrooms:player/overworld
execute if dimension backrooms:level0 run function backrooms:fx/tick
execute if dimension backrooms:level0 unless score @s br.cd matches 1.. if block ~ ~-0.5 ~ minecraft:crying_obsidian run function backrooms:player/exit
''')
# only do math when the player moves to a new block column
fn('player/overworld','''
execute store result score #x br.m run data get entity @s Pos[0]
execute store result score #z br.m run data get entity @s Pos[2]
execute if score @s br.x = #x br.m if score @s br.z = #z br.m run return 0
scoreboard players operation @s br.x = #x br.m
scoreboard players operation @s br.z = #z br.m
function backrooms:math/split
execute if function backrooms:math/is_portal run function backrooms:player/enter
''')
fn('math/split','''
scoreboard players operation #cx br.m = #x br.m
scoreboard players operation #cx br.m /= #10 br.m
scoreboard players operation #cz br.m = #z br.m
scoreboard players operation #cz br.m /= #10 br.m
scoreboard players operation #lx br.m = #x br.m
scoreboard players operation #lx br.m %= #10 br.m
scoreboard players operation #lz br.m = #z br.m
scoreboard players operation #lz br.m %= #10 br.m
''')
def rnd(dst,src,k):
    o='scoreboard players operation'
    return f'''{o} #f br.m = {src} br.m
{o} #f br.m += {k} br.m
{o} #f br.m *= #f br.m
{o} #g br.m = {src} br.m
{o} #g br.m *= {k} br.m
{o} #f br.m += #g br.m
{o} {dst} br.m += #f br.m
{o} {dst} br.m %= #10 br.m
'''
o='scoreboard players operation'
fn('math/is_portal',f'''
# Shuffles the 100 positions of this cell; the first <density> are portals.
# Input: #cx #cz #lx #lz. Returns 1 if portal, otherwise fails.
{o} #h br.m = #cx br.m
{o} #h br.m *= #mx br.m
{o} #t br.m = #cz br.m
{o} #t br.m *= #mz br.m
{o} #h br.m += #t br.m
{o} #h br.m += #seed br.cfg
{o} #h br.m *= #mh br.m
{o} #h br.m += #add br.m
{o} #h br.m /= #65536 br.m
{o} #k1 br.m = #h br.m
{o} #k1 br.m %= #10 br.m
{o} #h br.m /= #10 br.m
{o} #k2 br.m = #h br.m
{o} #k2 br.m %= #10 br.m
{o} #h br.m /= #10 br.m
{o} #k3 br.m = #h br.m
{o} #k3 br.m %= #10 br.m
{o} #a br.m = #lz br.m
{o} #b br.m = #lx br.m
{rnd('#a','#b','#k1')}{rnd('#b','#a','#k2')}{rnd('#a','#b','#k3')}{o} #a br.m *= #10 br.m
{o} #a br.m += #b br.m
execute if score #a br.m < #density br.cfg run return 1
return fail
''')
fn('player/enter','''
execute store result score @s br.ox run data get entity @s Pos[0]
execute store result score @s br.oy run data get entity @s Pos[1]
execute store result score @s br.oz run data get entity @s Pos[2]
scoreboard players set @s br.cd 100
playsound minecraft:block.portal.travel ambient @s ~ ~ ~ 0.4 0.5
effect give @s minecraft:blindness 2 0 true
execute in backrooms:level0 run tp @s ~ 2 ~
execute at @s run spreadplayers ~ ~ 0 8 under 6 false @s
title @s actionbar {"text":"You slipped through the floor...","color":"yellow"}
''')
fn('player/leave','''
scoreboard players set @s br.leave 0
execute if dimension backrooms:level0 run function backrooms:player/exit
''')
fn('player/exit','''
scoreboard players set @s br.cd 200
effect give @s minecraft:blindness 2 0 true
execute unless score @s br.oy = @s br.oy run return run execute in minecraft:overworld run spreadplayers 0 0 0 16 false @s
execute store result storage backrooms:tmp x int 1 run scoreboard players get @s br.ox
execute store result storage backrooms:tmp y int 1 run scoreboard players get @s br.oy
execute store result storage backrooms:tmp z int 1 run scoreboard players get @s br.oz
function backrooms:player/return with storage backrooms:tmp
''')
fn('player/return','$execute in minecraft:overworld run tp @s $(x) $(y) $(z)')

# ---------- debug: show portals in your current 10x10 cell ----------
fn('debug/show','''
execute unless dimension minecraft:overworld run return fail
execute store result score #x br.m run data get entity @s Pos[0]
execute store result score #z br.m run data get entity @s Pos[2]
function backrooms:math/split
scoreboard players operation #sx br.m = #lx br.m
scoreboard players operation #sz br.m = #lz br.m
execute at @s align xyz positioned ~0.5 ~0.2 ~0.5 run function backrooms:debug/back_x
''')
# walk to the cell's north-west corner
fn('debug/back_x','''
execute if score #sx br.m matches 1.. run return run function backrooms:debug/shift_x
function backrooms:debug/back_z
''')
fn('debug/shift_x','''
scoreboard players remove #sx br.m 1
execute positioned ~-1 ~ ~ run function backrooms:debug/back_x
''')
fn('debug/back_z','''
execute if score #sz br.m matches 1.. run return run function backrooms:debug/shift_z
scoreboard players set #lz br.m 0
function backrooms:debug/rows
''')
fn('debug/shift_z','''
scoreboard players remove #sz br.m 1
execute positioned ~ ~ ~-1 run function backrooms:debug/back_z
''')
fn('debug/rows','''
scoreboard players set #lx br.m 0
function backrooms:debug/row
scoreboard players add #lz br.m 1
execute if score #lz br.m matches ..9 positioned ~ ~ ~1 run function backrooms:debug/rows
''')
fn('debug/row','''
execute if function backrooms:math/is_portal run particle minecraft:dust{color:[1.0,0.0,0.0],scale:2.0} ~ ~ ~ 0 0 0 0 10 force @s
scoreboard players add #lx br.m 1
execute if score #lx br.m matches ..9 positioned ~1 ~ ~ run function backrooms:debug/row
''')

j('predicate/on_ground',{"condition":"minecraft:entity_properties","entity":"this","predicate":{"flags":{"is_on_ground":True}}})
# ---------- dimension ----------
j('dimension_type/level0',{"ambient_light":0.02,"bed_works":False,"coordinate_scale":1.0,"effects":"minecraft:the_nether",
 "fixed_time":6000,"has_ceiling":True,"has_raids":False,"has_skylight":False,"height":32,"logical_height":32,"min_y":0,
 "infiniburn":"#minecraft:infiniburn_overworld","monster_spawn_block_light_limit":0,"monster_spawn_light_level":0,
 "natural":False,"piglin_safe":False,"respawn_anchor_works":False,"ultrawarm":False})
def L(b,h): return {"block":"minecraft:"+b,"height":h}
j('dimension/level0',{"type":"backrooms:level0","generator":{"type":"minecraft:flat","settings":{
 "biome":"backrooms:level0","features":True,"lakes":False,
 "layers":[L('bedrock',1),L('light_gray_terracotta',1),L('air',4),L('mushroom_stem',1),L('bedrock',1)],
 "structure_overrides":["backrooms:office","backrooms:clutter","backrooms:leaks","backrooms:exits","backrooms:skulls","backrooms:warnings","backrooms:supplies","backrooms:darkness"]}}})
j('worldgen/biome/level0',{"carvers":[],"downfall":0.0,"temperature":0.8,"has_precipitation":False,
 "effects":{"fog_color":0xA8A078,"sky_color":0xA8A078,"water_color":4159204,"water_fog_color":329011,
   "music_volume":0.0,   "mood_sound":{"block_search_extent":8,"offset":2.0,"sound":"minecraft:ambient.cave","tick_delay":6000}},
 "features":[[]]*9+[[f"backrooms:floor_{d}{o}" for d in ("east","south") for o in (0,4,8,12)]+["backrooms:damp","backrooms:lights_a","backrooms:lights_b"]],
 "spawn_costs":{},"spawners":{k:[] for k in ["ambient","axolotls","creature","misc","monster","underground_water_creature","water_ambient","water_creature"]}})
def S(b): return {"type":"minecraft:simple_state_provider","state":{"Name":"minecraft:"+b}}
def M(b): return {"type":"minecraft:matching_blocks","blocks":"minecraft:"+b}
def disk(target,state,r,hh): return {"type":"minecraft:disk","config":{"half_height":hh,"radius":r,"target":M(target),
   "state_provider":{"fallback":S(state),"rules":[]}}}
def Y(y): return {"type":"minecraft:height_range","height":{"type":"minecraft:constant","value":{"absolute":y}}}
def OFF(n): return {"type":"minecraft:random_offset","xz_spread":n,"y_spread":0}
j('worldgen/configured_feature/damp',disk('light_gray_terracotta','brown_terracotta',{"type":"minecraft:uniform","min_inclusive":2,"max_inclusive":4},0))
j('worldgen/placed_feature/damp',{"feature":"backrooms:damp","placement":[{"type":"minecraft:count","count":2},{"type":"minecraft:in_square"},Y(1)]})
def seg(n,b): return {"height":n,"provider":S(b)}
def W(name,w,props=None):
    d={"Name":"minecraft:"+name}
    if props: d["Properties"]=props
    return {"data":d,"weight":w}
PANEL={"type":"minecraft:weighted_state_provider","entries":[W('ochre_froglight',92),W('gray_concrete',4),W('redstone_lamp',4,{"lit":"true"})]}
j('worldgen/configured_feature/lights',{"type":"minecraft:block_column","config":{"direction":"east",
 "allowed_placement":{"type":"minecraft:true"},"prioritize_tip":False,
 "layers":[{"height":2,"provider":PANEL},seg(6,'mushroom_stem'),{"height":2,"provider":PANEL}]}})
for n,off in (('a',3),('b',11)):
    j(f'worldgen/placed_feature/lights_{n}',{"feature":"backrooms:lights","placement":[Y(6),OFF(off)]})

for d in ('east','south'):
    j(f'worldgen/configured_feature/floor_{d}',{"type":"minecraft:block_column","config":{"direction":d,
      "allowed_placement":{"type":"minecraft:true"},"prioritize_tip":False,
      "layers":[x for _ in range(4) for x in (seg(1,'dripstone_block'),seg(3,'light_gray_terracotta'))]}})
    for o in (0,4,8,12):
        j(f'worldgen/placed_feature/floor_{d}{o}',{"feature":f"backrooms:floor_{d}","placement":[Y(1),OFF(o)]})

# ---------- structures ----------
class B(int): pass
class D(float): pass
class F(float): pass
def nbt(v):
    if isinstance(v,B): return 1,struct.pack('>b',v)
    if isinstance(v,D): return 6,struct.pack('>d',v)
    if isinstance(v,F): return 5,struct.pack('>f',v)
    if isinstance(v,int): return 3,struct.pack('>i',v)
    if isinstance(v,str): b=v.encode(); return 8,struct.pack('>H',len(b))+b
    if isinstance(v,list):
        items=[nbt(x) for x in v]; t=items[0][0] if items else 0
        return 9,bytes([t])+struct.pack('>i',len(items))+b''.join(x[1] for x in items)
    out=b''
    for k,x in v.items():
        t,d=nbt(x); out+=bytes([t])+struct.pack('>H',len(k))+k.encode()+d
    return 10,out+b'\0'
def state(b):
    if '[' not in b: return {"Name":"minecraft:"+b}
    n,p=b[:-1].split('[')
    return {"Name":"minecraft:"+n,"Properties":dict(kv.split('=') for kv in p.split(','))}
def template(name,cells,entities=(),data=None,size=None):
    names=sorted(set(cells.values()))
    size=size or [max(p[i] for p in cells)+1 for i in range(3)]
    blocks=[]
    for p,b in sorted(cells.items()):
        e={"pos":list(p),"state":names.index(b)}
        if data and p in data: e["nbt"]=data[p]
        elif b.startswith('barrel'): e["nbt"]={"id":"minecraft:barrel","LootTable":"backrooms:barrel"}
        blocks.append(e)
    root={"DataVersion":4189,"size":size,"palette":[state(n) for n in names],"blocks":blocks,"entities":list(entities)}
    os.makedirs(NS+'/structure',exist_ok=True)
    with gzip.GzipFile(f'{NS}/structure/{name}.nbt','wb',mtime=0) as f: f.write(b'\x0a\x00\x00'+nbt(root)[1])
WALL='smooth_sandstone'
def box(c,xs,zs,h,b):
    for x in xs:
        for z in zs:
            for y in range(h): c[(x,y,z)]=b
WALL,COL='stripped_bamboo_block','smooth_sandstone'
R=range
def door(c,x,z,facing,opened,wood):
    for y,h in ((0,'lower'),(1,'upper')):
        c[(x,y,z)]=f'{wood}_door[half={h},facing={facing},hinge=left,open={opened}]'
    for y in (2,3): c[(x,y,z)]=WALL
def run(c,xs,zs,b=WALL,ys=R(4)):
    for x in xs:
        for y in ys:
            for z in zs: c[(x,y,z)]=b
def pane(kind,axis):
    a,b,cc,d=('true','true','false','false') if axis=='x' else ('false','false','true','true')
    return f'{kind}[east={a},west={b},north={cc},south={d}]'
def painting(x,y,z,facing,variant):
    return {"pos":[D(x+.5),D(y+.5),D(z+.5)],"blockPos":[x,y,z],
            "nbt":{"id":"minecraft:painting","variant":"minecraft:"+variant,"facing":B(facing)}}
def module(name,c,ents=()):
    for p,b in list(c.items()):
        if 'glass_pane' in b: c[p]=WALL
        elif 'iron_bars' in b: del c[p]
    for p,b in list(c.items()):
        if p[1]==0 and b==WALL: c[p]='cut_sandstone'
    template(name,c,ents,size=[16,4,16])

# glass conference room with a long table
c={}
run(c,R(2,14),[3],pane('glass_pane','x')); run(c,R(2,14),[12],pane('glass_pane','x'))
run(c,[2],R(4,12),pane('glass_pane','z')); run(c,[13],R(4,12),pane('glass_pane','z'))
for x,z in ((2,3),(13,3),(2,12),(13,12)): run(c,[x],[z],COL)
for x in (7,8):
    for y in R(4): c.pop((x,y,12))
for x in R(5,11):
    for z in (7,8): c[(x,0,z)]='spruce_trapdoor[half=top,open=false]'
    c[(x,0,5)]='oak_stairs[facing=north,half=bottom]'; c[(x,0,10)]='oak_stairs[facing=south,half=bottom]'
module('conference',c)
# narrow hallway with doors, some ajar, some onto blank walls
c={}
run(c,R(16),[6]); run(c,R(16),[9])
door(c,3,6,'south','false','dark_oak'); door(c,8,9,'north','true','spruce'); door(c,12,6,'south','true','dark_oak')
run(c,[3],[5]); door(c,13,9,'north','false','spruce'); run(c,[13],[10])
module('hallway',c,[painting(6,1,7,0,'kebab')])
# corner office
c={}
run(c,R(2,13),[2]); run(c,[2],R(3,13)); run(c,R(3,13),[12]); run(c,[12],R(3,12))
for y in R(4): c.pop((12,y,7))
door(c,12,8,'east','true','dark_oak')
run(c,[3,4,5],[3],'bookshelf',R(3)); run(c,[11],[3,4],'bookshelf',R(2))
c[(7,0,6)]=c[(8,0,6)]=c[(9,0,6)]='dark_oak_trapdoor[half=top,open=false]'
c[(8,0,4)]='oak_stairs[facing=north,half=bottom]'; c[(11,0,11)]='potted_dead_bush'
c[(3,3,11)]=c[(11,3,11)]=c[(6,3,3)]='cobweb'
ents=[painting(5,1,11,2,'alban'),painting(3,1,8,3,'aztec')]
module('corner_office_loot',{**c,(11,0,3):'barrel[facing=west,open=false]'},ents); module('corner_office',c,ents)
# two small offices side by side, open doorways
c={}
run(c,R(1,15),[3]); run(c,[1,8,14],R(4,11)); run(c,R(1,15),[11])
for x in (4,5,11,12):
    for y in R(4): c.pop((x,y,11))
for x in (3,10):
    c[(x,0,5)]=c[(x+1,0,5)]='birch_trapdoor[half=top,open=false]'
    c[(x,0,6)]='gray_carpet'
run(c,[7],[4,5],'bookshelf',R(2)); c[(13,0,4)]='potted_fern'; c[(2,3,4)]='cobweb'
for x in (10,11,12): c[(x,3,4)]=pane('iron_bars','x')
module('twin_offices_loot',{**c,(7,0,5):'barrel[facing=west,open=false]'}); module('twin_offices',c)
# full-height cubicle bays
c={}
run(c,R(2,15),[7])
for x in (2,6,10,14): run(c,[x],R(3,12))
for x in (3,7,11):
    c[(x,0,5)]=c[(x+1,0,5)]='spruce_trapdoor[half=top,open=false]'; c[(x+1,0,9)]='white_carpet'
c[(5,3,6)]=c[(13,3,8)]='cobweb'; c[(9,0,11)]='flower_pot'
module('cubicles',c)
c={}
run(c,R(0,6),[7]); run(c,R(9,16),[7]); run(c,[2],[8],'bookshelf',R(3))
for x in (11,12,13): c[(x,3,8)]=pane('iron_bars','x')
module('partition',c,[painting(4,1,8,0,'kebab')])
c={}
for x in (3,11):
    for z in (3,11): run(c,[x,x+1],[z,z+1],COL)
c[(5,0,3)]='potted_dead_bush'; c[(5,3,4)]='cobweb'
module('columns',c)
c={}; run(c,[7],[7],COL)
module('open_loot',{**c,(8,0,7):'barrel[facing=east,open=false]'}); module('open',c)

def around(c,xs,ys,zs):   # clear anything that would block a prop
    for x in xs:
        for y in ys:
            for z in zs: c.setdefault((x,y,z),'air')
# chair facing a wall
c={}; box(c,R(0,5),[0],4,WALL); c[(2,0,2)]='oak_stairs[facing=south,half=bottom]'
around(c,R(0,5),R(4),R(1,5)); template('chair',c)
# empty desk
c={(x,1,2):'oak_slab[type=bottom]' for x in R(1,4)}
c[(1,0,2)]=c[(3,0,2)]='oak_fence'; around(c,R(0,5),R(4),R(0,5)); template('desk',c)
# exit sign on a solid wall
c={}; box(c,R(0,5),[0],4,WALL); c[(2,2,1)]='birch_wall_sign[facing=south]'
around(c,R(0,5),R(4),R(1,4))
text={"messages":['""','"EXIT \u2192"','""','""'],"color":"green","has_glowing_text":B(1)}
blank={"messages":['""']*4,"color":"black","has_glowing_text":B(0)}
template('exit_sign',c,data={(2,2,1):{"id":"minecraft:sign","front_text":text,"back_text":blank,"is_waxed":B(1)}})
# leak: soggy carpet, stained ceiling, and a marker that drips
c={}
for x,z in [(1,0),(0,1),(1,1),(2,1),(1,2),(2,2)]:
    c[(x,0,z)]='brown_wool'; c[(x,5,z)]='brown_terracotta' if (x+z)%2 else 'packed_mud'
c[(1,0,1)]='mud'
template('leak',c,entities=[{"pos":[D(1.5),D(4.9),D(1.5)],"blockPos":[1,4,1],
    "nbt":{"id":"minecraft:marker","Tags":["br.drip"]}}])
# way out
c={(x,0,z):'crying_obsidian' for x in R(3) for z in R(3)}
for y in R(1,5): c[(0,y,1)]=c[(2,y,1)]='black_concrete'
c[(1,4,1)]='verdant_froglight'
around(c,R(3),R(1,5),R(3)); template('exit',c)

def structure(name,temps,y,spacing,sep,salt,step):
    j(f'worldgen/template_pool/{name}',{"fallback":"minecraft:empty","elements":[{"weight":w,"element":{
      "element_type":"minecraft:single_pool_element","location":"backrooms:"+t,"processors":"minecraft:empty","projection":"rigid"}} for t,w in temps]})
    j(f'worldgen/structure/{name}',{"type":"minecraft:jigsaw","biomes":"backrooms:level0","step":step,
      "spawn_overrides":{},"start_pool":"backrooms:"+name,"size":1,"start_height":{"absolute":y},
      "max_distance_from_center":80,"use_expansion_hack":False})
    j(f'worldgen/structure_set/{name}',{"structures":[{"structure":"backrooms:"+name,"weight":1}],
      "placement":{"type":"minecraft:random_spread","spacing":spacing,"separation":sep,"salt":salt}})
# one office module in every chunk, then props, leaks and exits on top
# the *_loot rooms have a barrel: 4 chunks in 210, about one barrel every 52 chunks
structure('office',[('conference',20),('hallway',30),('corner_office',29),('corner_office_loot',1),('twin_offices',29),('twin_offices_loot',1),
  ('cubicles',30),('partition',20),('columns',20),('open',28),('open_loot',2)],3,1,0,918273,'surface_structures')
structure('clutter',[('chair',1),('desk',2),('exit_sign',1)],3,7,3,246810,'underground_decoration')
structure('leaks',[('leak',1)],2,4,2,135791,'top_layer_modification')
# skulls with redstone dust
dust='redstone_wire[north=none,south=none,east=none,west=none,power=0]'
template('skull_a',{(1,0,1):'skeleton_skull[rotation=3]',(2,0,1):dust,(2,0,2):dust,(0,0,0):dust})
template('skull_b',{(1,0,1):'skeleton_skull[rotation=11]',(0,0,1):dust,(2,0,2):'skeleton_skull[rotation=6]',(1,0,2):dust})
# warning signs
blank={"messages":['""']*4,"color":"black","has_glowing_text":B(0)}
for i,lines in enumerate([["","DON'T LOOK","BACK",""],["","HE IS","BEHIND YOU",""],["KEEP YOUR","LIGHT ON","",""],["","THERE IS","NO EXIT",""]]):
    front={"messages":[json.dumps(x) for x in lines],"color":"red","has_glowing_text":B(1)}
    template(f'warn{i}',{(0,0,0):f'spruce_sign[rotation={[0,4,8,12][i]}]'},data={(0,0,0):{"id":"minecraft:sign","front_text":front,"back_text":front,"is_waxed":B(1)}})
# supply barrels in the open
template('supply',{(0,0,0):'barrel[facing=up,open=false]'})
# dark zones: swaps a 48x48 patch of ceiling (lights included) for plain ceiling
template('dark',{(x,0,z):'mushroom_stem' for x in range(48) for z in range(48)})
def leather(rgb): return {"id":"minecraft:leather_%s","count":1,"components":{"minecraft:dyed_color":{"rgb":rgb}}}
def outfit(boots,legs,chest,head=None):
    return [{**leather(c),"id":"minecraft:leather_"+n} for n,c in (('boots',boots),('leggings',legs),('chestplate',chest))]+[{"id":"minecraft:skeleton_skull","count":1} if head is None else head]
def rot(*a): return [F(x) for x in a]
SIT={"Head":rot(38,0,9),"Body":rot(0,0,0),"LeftLeg":rot(-88,-14,0),"RightLeg":rot(-90,11,0),"LeftArm":rot(-24,0,-10),"RightArm":rot(-12,0,12)}
HANG={"Head":rot(42,0,-6),"Body":rot(0,0,0),"LeftLeg":rot(0,0,-2),"RightLeg":rot(0,0,2),"LeftArm":rot(-4,0,-5),"RightArm":rot(-7,0,6)}
def body(name,clothes,pose,y,yaw,extra,kind='armor_stand'):
    c={(x,h,z):'air' for x in R(3) for h in R(3) for z in R(3)}; c.update(extra)
    e={"id":"minecraft:"+kind,"Tags":["br.corpse"],"Invulnerable":B(1),"NoGravity":B(1),"Silent":B(1),"Rotation":rot(yaw,40 if kind=='skeleton' else 0),"ArmorItems":clothes}
    if kind=='armor_stand': e.update({"Marker":B(1),"ShowArms":B(1),"NoBasePlate":B(1),"DisabledSlots":4144959,"Pose":pose})
    else: e.update({"NoAI":B(1),"PersistenceRequired":B(1),"CanPickUpLoot":B(0),"ArmorDropChances":rot(0,0,0,0)})
    click={"id":"minecraft:interaction","width":F(1.1),"height":F(1.25 if y<0 else 2.05),"response":B(1),"Tags":["br.click","br.body"]}
    template(name,c,[{"pos":[D(1.5),D(y),D(1.5)],"blockPos":[1,0,1],"nbt":e},{"pos":[D(1.5),D(0),D(1.5)],"blockPos":[1,0,1],"nbt":click}])
body('body_sit_a',outfit(0x3A2E22,0x2F3B4A,0x7A6A3A),SIT,-0.6,20,{(2,0,0):'skeleton_skull[rotation=3]',(0,0,2):dust,(1,0,2):dust})
body('body_sit_b',outfit(0x1E1E1E,0x4A4238,0x6B2F2A),SIT,-0.6,200,{(0,0,0):'skeleton_skull[rotation=9]',(2,0,1):dust,(2,0,0):dust})
body('body_stand',outfit(0x2B2B2B,0x39424A,0x50563F),HANG,0,70,{(2,0,2):'skeleton_skull[rotation=13]',(0,0,1):dust})
body('body_skeleton',outfit(0x3A2E22,0x3B3B46,0x8A7B55,{}),None,0,250,{(0,0,2):'skeleton_skull[rotation=6]',(1,0,0):dust},'skeleton')
structure('skulls',[('skull_a',1),('skull_b',1),('body_sit_a',2),('body_sit_b',2),('body_stand',1),('body_skeleton',2)],3,4,2,112233,'underground_decoration')
structure('warnings',[(f'warn{i}',1) for i in range(4)],3,5,2,445566,'underground_decoration')
structure('supplies',[('supply',1)],3,10,5,778899,'underground_decoration')   # one per 100 chunks
structure('darkness',[('dark',1)],7,6,3,990011,'top_layer_modification')
structure('exits',[('exit',1)],2,14,6,564738,'top_layer_modification')

# ---------- soundscape, flicker, drips, mimic footsteps ----------
fn('fx/setup','\n'.join(f'scoreboard objectives add br.{n} dummy' for n in ['snd','step','id','life','hum','dark','black','phone','knock','whisp'])+'\nscoreboard players set #8 br.m 8\nscoreboard players set #60 br.m 60\nexecute unless score #dark br.cfg matches 0.. run scoreboard players set #dark br.cfg 0')
fn('fx/tick','''
execute unless score @s br.id matches 1.. run function backrooms:fx/new_player
scoreboard players remove @s br.snd 1
execute if score @s br.snd matches ..0 run function backrooms:fx/sound
scoreboard players remove @s br.step 1
execute if score @s br.step matches ..0 run function backrooms:fx/steps_start
function backrooms:fx/steps_run
scoreboard players remove @s br.hum 1
execute if score @s br.hum matches ..0 unless score @s br.black matches 1.. run function backrooms:fx/hum
scoreboard players remove @s br.black 1
execute if score @s br.black matches ..-3600 if predicate backrooms:chance/blackout run function backrooms:fx/blackout
scoreboard players remove @s br.phone 1
execute if score @s br.phone matches ..0 run function backrooms:fx/phone_start
function backrooms:fx/phone_run
scoreboard players remove @s br.knock 1
execute if score @s br.knock matches ..0 run function backrooms:fx/knock
scoreboard players remove @s br.whisp 1
execute if score @s br.whisp matches ..0 run function backrooms:fx/whisper
execute if score #dark br.cfg matches 1 run effect give @s minecraft:darkness 3 0 true
execute if predicate backrooms:chance/flicker run function backrooms:fx/flicker
execute at @e[type=marker,tag=br.drip,distance=..20] if predicate backrooms:chance/drip run function backrooms:fx/drip
''')
fn('fx/new_player','''
scoreboard players add #next br.id 1
scoreboard players operation @s br.id = #next br.id
execute store result score @s br.snd run random value 100..300
execute store result score @s br.step run random value 1200..2400
scoreboard players set @s br.hum 1
scoreboard players set @s br.black 0
execute store result score @s br.knock run random value 400..900
execute store result score @s br.whisp run random value 400..800
execute store result score @s br.phone run random value 2400..4800
''')
fn('fx/sound','''
execute store result score @s br.snd run random value 160..600
execute store result score #r br.m run random value 4..4
execute store result score #d br.m run random value 1..4
execute if score #d br.m matches 1 positioned ~9 ~2 ~3 run function backrooms:fx/pick
execute if score #d br.m matches 2 positioned ~-8 ~2 ~-5 run function backrooms:fx/pick
execute if score #d br.m matches 3 positioned ~4 ~1 ~-10 run function backrooms:fx/pick
execute if score #d br.m matches 4 positioned ~-3 ~1 ~9 run function backrooms:fx/pick
''')
fn('fx/pick','''
execute if score #r br.m matches 4 run playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 1
''')
fn('fx/hum','execute store result score @s br.hum run random value 180..520\nplaysound backrooms:ambient.hum ambient @s ~ ~ ~ 0.3 1')
fn('fx/blackout','''
scoreboard players set @s br.black 160
stopsound @s ambient backrooms:ambient.hum
scoreboard players set @s br.hum 1
effect give @s minecraft:darkness 8 0 true
playsound backrooms:deep.drone ambient @s ~ ~ ~ 1 0.8
''')
# scratching: search for a wall in four directions, starting at a random one
fn('fx/scratch','''
scoreboard players set #hit br.m 0
execute store result score #dir br.m run random value 0..3
function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
''')
dirs=['rotated 0 0','rotated 90 0','rotated 180 0','rotated -90 0']
fn('fx/scratch_try','\n'.join(f'execute if score #dir br.m matches {i} at @s anchored eyes positioned ^ ^ ^ {r} positioned ^ ^ ^2 run function backrooms:fx/ray' for i,r in enumerate(dirs))
 +'\nscoreboard players add #dir br.m 1\nexecute if score #dir br.m matches 4.. run scoreboard players set #dir br.m 0')
fn('fx/ray','''
execute if block ~ ~ ~ #backrooms:walls run return run function backrooms:fx/scratch_here
execute if entity @s[distance=..14] positioned ^ ^ ^0.5 run function backrooms:fx/ray
''')
fn('fx/scratch_here','''
scoreboard players set #hit br.m 1
execute if score #knock br.m matches 1 align xyz positioned ~0.5 ~0.5 ~0.5 run return run playsound backrooms:wall.knock ambient @s ~ ~ ~ 2 1
execute align xyz positioned ~0.5 ~0.5 ~0.5 run playsound backrooms:wall.scratch ambient @s ~ ~ ~ 1.8 0.9
''')
j('tags/block/walls',{"values":["minecraft:cut_sandstone","minecraft:smooth_sandstone","minecraft:bookshelf"]})
# phone: rings somewhere nearby, stops when you get close
fn('fx/phone_start','''
execute store result score @s br.phone run random value 3600..8400
execute store result score #d br.m run random value 1..4
execute if score #d br.m matches 1 run summon marker ~22 ~1 ~6 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 2 run summon marker ~-20 ~1 ~-9 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 3 run summon marker ~7 ~1 ~-23 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 4 run summon marker ~-8 ~1 ~21 {Tags:["br.phone","br.newp"]}
scoreboard players operation @e[type=marker,tag=br.newp] br.id = @s br.id
scoreboard players set @e[type=marker,tag=br.newp] br.life 900
tag @e[type=marker,tag=br.newp] remove br.newp
''')
fn('fx/phone_run','''
tag @s add br.me
scoreboard players operation #me br.m = @s br.id
execute as @e[type=marker,tag=br.phone] if score @s br.id = #me br.m at @s run function backrooms:fx/ring
tag @s remove br.me
''')
fn('fx/ring','''
scoreboard players remove @s br.life 1
scoreboard players operation #p br.m = @s br.life
scoreboard players operation #p br.m %= #60 br.m
execute if score #p br.m matches 0 run playsound backrooms:phone.ring ambient @p[tag=br.me] ~ ~ ~ 2 1
execute if entity @p[tag=br.me,distance=..6] run return run function backrooms:fx/hang_up
execute if score @s br.life matches ..0 run kill @s
''')
fn('fx/hang_up','stopsound @p[tag=br.me] ambient backrooms:phone.ring\nkill @s')
fn('fx/knock','''
execute store result score @s br.knock run random value 900..2000
scoreboard players set #knock br.m 1
function backrooms:fx/scratch
execute if score #hit br.m matches 0 run scoreboard players set @s br.knock 100
scoreboard players set #knock br.m 0
''')
fn('fx/whisper','''
execute store result score @s br.whisp run random value 400..800
execute store result score #r br.m run random value 1..2
execute if score #r br.m matches 1 at @s anchored eyes positioned ^0.9 ^ ^-0.8 run playsound backrooms:whisper ambient @s ~ ~ ~ 1 1
execute if score #r br.m matches 2 at @s anchored eyes positioned ^-0.9 ^ ^-0.8 run playsound backrooms:whisper ambient @s ~ ~ ~ 1 0.9
''')
fn('debug/knock','scoreboard players set @s br.knock 1')
fn('debug/whisper','scoreboard players set @s br.whisp 1')
fn('debug/blackout','function backrooms:fx/blackout')
fn('debug/phone','scoreboard players set @s br.phone 1')
j('predicate/chance/blackout',{"condition":"minecraft:random_chance","chance":0.0003})

fn('fx/drip','''
particle minecraft:falling_water ~ ~ ~ 0.2 0 0.2 0 1
execute if predicate backrooms:chance/drip_sound run playsound minecraft:block.pointed_dripstone.drip_water ambient @s ~ ~-3 ~ 0.6 1
''')
# flicker: the light grid repeats every 8 blocks, so only those spots are checked
fn('fx/flicker','''
execute store result score #gx br.m run data get entity @s Pos[0]
execute store result score #gz br.m run data get entity @s Pos[2]
scoreboard players operation #gx br.m /= #8 br.m
scoreboard players operation #gz br.m /= #8 br.m
scoreboard players operation #gx br.m *= #8 br.m
scoreboard players operation #gz br.m *= #8 br.m
execute store result storage backrooms:tmp gx int 1 run scoreboard players get #gx br.m
execute store result storage backrooms:tmp gz int 1 run scoreboard players get #gz br.m
function backrooms:fx/flicker_at with storage backrooms:tmp
''')
fn('fx/flicker_at','$execute positioned $(gx) 6 $(gz) run function backrooms:fx/flicker_grid')
fn('fx/flicker_grid','\n'.join(f'execute positioned ~{x+dx} ~ ~{z+3} run function backrooms:fx/lamp'
    for x in range(-24,25,8) for z in range(-24,25,8) for dx in (3,4)))
fn('fx/lamp','''
execute if block ~ ~ ~ minecraft:redstone_lamp if predicate backrooms:chance/toggle run function backrooms:fx/toggle
''')
fn('fx/toggle','''
execute store success score #on br.m if block ~ ~ ~ minecraft:redstone_lamp[lit=true]
execute if score #on br.m matches 1 run setblock ~ ~ ~ minecraft:redstone_lamp[lit=false]
execute if score #on br.m matches 0 run setblock ~ ~ ~ minecraft:redstone_lamp[lit=true]
''')
# mimic footsteps: a marker starts behind you and walks closer until you look
fn('fx/steps_start','''
execute store result score @s br.step run random value 2400..6000
execute rotated ~ 0 positioned ^ ^ ^-17 run summon marker ~ ~ ~ {Tags:["br.walk","br.new"]}
scoreboard players operation @e[type=marker,tag=br.new] br.id = @s br.id
scoreboard players set @e[type=marker,tag=br.new] br.life 120
tag @e[type=marker,tag=br.new] remove br.new
''')
fn('fx/steps_run','''
tag @s add br.me
scoreboard players operation #me br.m = @s br.id
execute as @e[type=marker,tag=br.walk] if score @s br.id = #me br.m run tag @s add br.cur
execute rotated ~ 0 positioned ^ ^ ^20 if entity @e[type=marker,tag=br.cur,distance=..20] run kill @e[type=marker,tag=br.cur]
execute as @e[type=marker,tag=br.cur] at @s run function backrooms:fx/walk
tag @e[type=marker,tag=br.cur] remove br.cur
tag @s remove br.me
''')
fn('fx/walk','''
scoreboard players remove @s br.life 1
scoreboard players operation #p br.m = @s br.life
scoreboard players operation #p br.m %= #8 br.m
execute if score #p br.m matches 0 facing entity @p[tag=br.me] feet rotated ~ 0 run tp @s ^ ^ ^1.6
execute if score #p br.m matches 0 at @s run playsound backrooms:step.carpet ambient @p[tag=br.me] ~ ~ ~ 1.2 1
execute if score @s br.life matches ..0 run kill @s
execute if entity @p[tag=br.me,distance=..7] run kill @s
''')
fn('debug/footsteps','scoreboard players set @s br.step 1')
fn('debug/sound','scoreboard players set @s br.snd 1')
for n,p in dict(flicker=0.25,toggle=0.12,drip=0.08,drip_sound=0.25).items():
    j('predicate/chance/'+n,{"condition":"minecraft:random_chance","chance":p})

# ---------- resource pack: fluorescent hum ----------
put(RP+'/pack.mcmeta',{"pack":{"pack_format":46,"description":"Backrooms hum"}})
os.makedirs(RP+'/assets/backrooms/sounds',exist_ok=True)
SOUNDS={
 'hum':("0.08*sin(2*PI*100*t)+0.045*sin(2*PI*200*t)+0.02*sin(2*PI*300*t)+0.005*(random(0)-0.5)",8,'anull'),
 'pop':("0.8*(random(0)-0.5)*(exp(-60*t)+exp(-90*abs(t-0.17))+0.6*exp(-120*abs(t-0.31)))",0.5,'highpass=f=1200'),
 'click':("0.7*(random(0)-0.5)*(exp(-150*t)+exp(-200*abs(t-0.06)))",0.15,'highpass=f=2000'),
 'buzz':("(0.2*sgn(sin(2*PI*100*t))+0.2*(random(0)-0.5))*gt(sin(2*PI*7*t)+sin(2*PI*3.3*t),0.3)",1.8,'bandpass=f=900:w=1400,afade=t=out:st=1.4:d=0.4'),
 'scratch':("(random(0)-0.5)*pow(abs(sin(2*PI*2.5*t)),6)*(0.6+0.4*sin(2*PI*31*t))",2.4,'bandpass=f=2200:w=1500,lowpass=f=3000,afade=t=out:st=1.8:d=0.6'),
 'phone':("0.25*(sin(2*PI*440*t)+sin(2*PI*480*t))*gt(sin(2*PI*20*t),0)*(lt(t,0.4)+between(t,0.6,1.0))",1.2,'highpass=f=300'),
 'drone':("0.45*sin(2*PI*43*t)+0.3*sin(2*PI*46*t)+0.15*sin(2*PI*65*t)",9,'afade=t=in:d=3,afade=t=out:st=5:d=4')}
for n,(expr,dur,filt) in SOUNDS.items():
    sound(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',f"aevalsrc='{expr}':d={dur}:s=44100",
      '-af',filt,'-c:a','libvorbis',f'{RP}/assets/backrooms/sounds/{n}.ogg'])
def make(n,expr,dur,filt):
    sound(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',f"aevalsrc='{expr}':d={dur}:s=44100",
      '-af',filt,'-ac','1','-c:a','libvorbis',f'{RP}/assets/backrooms/sounds/{n}.ogg'])
# soft swelling hum so each repeat fades in and out
make('hum',"0.08*sin(2*PI*100*t)+0.035*sin(2*PI*200*t)+0.012*sin(2*PI*300*t)",8,'afade=t=in:d=2.5,afade=t=out:st=5:d=3')
for i in range(1,5):
    make(f'step{i}',f"(random({i})-0.5)*(exp(-28*t)*min(1,t*200)+0.4*exp(-45*abs(t-0.07)))+0.25*sin(2*PI*{60+i*7}*t)*exp(-35*t)",0.25,f'lowpass=f={600+i*90},volume=2.2')
K="(0.9*sin(2*PI*180*u)*exp(-45*u)+0.6*sin(2*PI*410*u)*exp(-70*u)+0.35*sin(2*PI*95*u)*exp(-30*u)+0.9*(random(0)-0.5)*exp(-300*u))*gte(t,{s})"
make('knock','+'.join(K.format(s=x).replace('u',f'(t-{x})') if False else K.format(s=x).replace('*u)',f'*(t-{x}))') for x in (0.02,0.5,0.98)),1.5,'alimiter=limit=0.9:level=true')
for i,(rate,f) in enumerate(((4.3,1800),(5.6,2300),(3.7,1500)),1):
    make(f'whisper{i}',f"(random({i})-0.5)*pow(abs(sin(PI*{rate}*t+sin(2.3*t*{i}))),1.5)*(0.7+0.3*sin(2*PI*{rate*0.37}*t))",2.2,
      f'highpass=f=500,equalizer=f={f}:w=900:t=h:g=10,lowpass=f=6000,afade=t=in:d=0.2,afade=t=out:st=1.7:d=0.5,loudnorm=I=-14:TP=-1,aresample=44100')
put(RP+'/assets/backrooms/sounds.json',{e:{"sounds":[{"name":"backrooms:"+f}]} for e,f in
  {'ambient.hum':'hum','static.pop':'pop','static.click':'click','ballast.buzz':'buzz','wall.scratch':'scratch','deep.drone':'drone','phone.ring':'phone','wall.knock':'knock'}.items()}|
  {'step.carpet':{"sounds":[f"backrooms:step{i}" for i in range(1,5)]},'whisper':{"sounds":[f"backrooms:whisper{i}" for i in range(1,4)]}})
for d,z in ((DP,'backrooms_datapack.zip'),(RP,'ressources.zip')):
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for r,_,fs in os.walk(d):
            for x in fs:
                if not x.endswith('.zip'): f.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),d))

# drop the scratching sound and repack
import re as _re
p=NS+'/function/fx/scratch_here.mcfunction'
t=_re.sub(r'.*backrooms:wall\.scratch.*\n?','',open(p).read()); open(p,'w').write(t)
with zipfile.ZipFile('backrooms_datapack.zip','w',zipfile.ZIP_DEFLATED) as f:
    for r,_,fs in os.walk(DP):
        for x in fs: f.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),DP))

# ---------- the stalker ----------
def edit(n,a,b):
    p=f'{NS}/function/{n}.mcfunction'; t=open(p).read(); assert a in t,(n,a); open(p,'w').write(t.replace(a,b,1))
edit('load','[Backrooms v5]','[Backrooms v6]')
edit('load','scoreboard objectives add br.cfg dummy\n','scoreboard objectives add br.cfg dummy\nscoreboard objectives add br.stk dummy\nscoreboard objectives add br.seen dummy\nscoreboard objectives add br.age dummy\n')
edit('fx/new_player','scoreboard players operation @s br.id = #next br.id\n','scoreboard players operation @s br.id = #next br.id\nexecute store result score @s br.stk run random value 600..1200\n')
p=NS+'/function/fx/tick.mcfunction'; open(p,'a').write('function backrooms:stalk/player\n')
edit('tick','execute as @a','execute as @e[type=armor_stand,tag=br.stalker] at @s run function backrooms:stalk/cleanup\nexecute as @a')
floor=["minecraft:light_gray_terracotta","minecraft:dripstone_block","minecraft:brown_terracotta"]
j('tags/block/floor',{"values":floor})
j('tags/block/opaque',{"values":["#backrooms:walls","minecraft:dark_oak_door","minecraft:spruce_door","minecraft:mushroom_stem","minecraft:barrel"]})

fn('stalk/player','''
tag @s add br.me
scoreboard players operation #me br.m = @s br.id
scoreboard players set #has br.m 0
execute as @e[type=armor_stand,tag=br.stalker] if score @s br.id = #me br.m at @s run function backrooms:stalk/watch
execute if score #has br.m matches 0 run scoreboard players remove @s br.stk 1
execute if score #has br.m matches 0 if score @s br.stk matches ..0 run function backrooms:stalk/search
tag @s remove br.me
''')
# try a few random spots per tick until one works
fn('stalk/search','''
scoreboard players set #tries br.m 4
function backrooms:stalk/try
''')
fn('stalk/try','''
summon armor_stand ~ ~ ~ {Tags:["br.probe"],Invisible:1b,NoGravity:1b,Invulnerable:1b,NoBasePlate:1b,DisabledSlots:4144959}
spreadplayers ~ ~ 0 22 under 6 false @e[type=armor_stand,tag=br.probe]
execute as @e[type=armor_stand,tag=br.probe] at @s if function backrooms:stalk/good_spot run function backrooms:stalk/appear
kill @e[type=armor_stand,tag=br.probe]
scoreboard players remove #tries br.m 1
execute if score #has br.m matches 0 if score #tries br.m matches 1.. run function backrooms:stalk/try
''')
# on the floor, 9-28 blocks away, beside a wall, can see its player, out of the player's view
fn('stalk/good_spot','''
execute unless block ~ ~-0.5 ~ #backrooms:floor run return fail
execute unless entity @a[tag=br.me,distance=9..28] run return fail
scoreboard players set #wall br.m 0
execute if block ~1 ~1 ~ #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~-1 ~1 ~ #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~ ~1 ~1 #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~ ~1 ~-1 #backrooms:walls run scoreboard players set #wall br.m 1
execute if score #wall br.m matches 0 run return fail
execute unless function backrooms:stalk/sees_player run return fail
tag @s add br.target
execute store result score #view br.m run execute as @a[tag=br.me] run function backrooms:stalk/angle_wide
tag @s remove br.target
execute if score #view br.m matches 1 run return fail
return 1
''')
fn('stalk/sees_player','''
scoreboard players set #steps br.m 64
return run execute at @s anchored eyes facing entity @a[tag=br.me,limit=1] eyes positioned ^ ^ ^ run function backrooms:stalk/ray
''')
fn('stalk/ray','''
execute if block ~ ~ ~ #backrooms:opaque run return 0
execute positioned ~-0.5 ~-0.5 ~-0.5 if entity @a[tag=br.me,dx=0,dy=0,dz=0] run return 1
scoreboard players remove #steps br.m 1
execute if score #steps br.m matches ..0 run return 0
return run execute positioned ^ ^ ^0.5 run function backrooms:stalk/ray
''')
# is the tagged stalker inside this player's view? compares look direction with direction to it
for name,chord in (('angle_wide',1.2),('angle_look',0.8)):
    fn('stalk/'+name,f'''
execute at @s anchored eyes facing entity @e[type=armor_stand,tag=br.target,limit=1] eyes positioned ^ ^ ^ run summon marker ^ ^ ^1 {{Tags:["br.dir"]}}
scoreboard players set #in br.m 0
execute at @s anchored eyes positioned ^ ^ ^ positioned ^ ^ ^1 if entity @e[type=marker,tag=br.dir,distance=..{chord}] run scoreboard players set #in br.m 1
kill @e[type=marker,tag=br.dir]
return run scoreboard players get #in br.m
''')
def item(i,rgb=None):
    c=f',components:{{"minecraft:dyed_color":{{rgb:{rgb}}}}}' if rgb is not None else ''
    return f'{{id:"minecraft:{i}",count:1{c}}}'
armor=','.join([item('leather_boots',4868682),item('leather_leggings',3356054),item('leather_chestplate',33410),item('player_head')])
fn('stalk/appear',f'''
data merge entity @s {{ArmorItems:[{armor}]}}
tag @s add br.stalker
tag @s remove br.probe
scoreboard players operation @s br.id = #me br.m
scoreboard players set @s br.seen 0
scoreboard players set @s br.age 0
tp @s ~ ~ ~ facing entity @a[tag=br.me,limit=1] feet
scoreboard players set #has br.m 1
''')
fn('stalk/watch','''
scoreboard players set #has br.m 1
scoreboard players add @s br.age 1
tp @s ~ ~ ~ facing entity @a[tag=br.me,limit=1] feet
execute unless entity @a[tag=br.me,distance=..36] run return run function backrooms:stalk/vanish
execute if entity @a[distance=..6,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score @s br.age matches 900.. run return run function backrooms:stalk/vanish
tag @s add br.target
scoreboard players set #looked br.m 0
execute as @a[distance=..40,gamemode=!spectator] if function backrooms:stalk/angle_look run scoreboard players set #looked br.m 1
tag @s remove br.target
execute if score #looked br.m matches 1 if function backrooms:stalk/sees_player run scoreboard players add @s br.seen 1
execute if score @s br.seen matches 6.. run function backrooms:stalk/vanish
''')
fn('stalk/vanish','''
execute store result score @a[tag=br.me] br.stk run random value 500..1400
kill @s
''')
# remove stalkers whose player left the Backrooms or logged off
fn('stalk/cleanup','''
scoreboard players operation #o br.m = @s br.id
scoreboard players set #owned br.m 0
execute as @a[distance=0..] if score @s br.id = #o br.m run scoreboard players set #owned br.m 1
execute if score #owned br.m matches 0 run kill @s
''')
fn('debug/stalker','''
kill @e[type=armor_stand,tag=br.stalker]
execute as @a run scoreboard players set @s br.stk 1
''')
with zipfile.ZipFile('backrooms_datapack.zip','w',zipfile.ZIP_DEFLATED) as f:
    for r,_,fs in os.walk(DP):
        for x in fs: f.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),DP))

# ---------- v7: loot, flashlight, glowing eyes, new sounds ----------
edit('load','[Backrooms v6]','[Backrooms v7]')
edit('load','scoreboard objectives add br.cfg dummy\n','scoreboard objectives add br.cfg dummy\nscoreboard objectives add br.bat dummy\nscoreboard objectives add br.click dummy\n')
def drop(n,needle):
    p=f'{NS}/function/{n}.mcfunction'; t=open(p).read()
    open(p,'w').write(''.join(l for l in t.splitlines(True) if needle not in l))
drop('fx/whisper','playsound'); drop('fx/tick','fx/whisper')
edit('fx/hum','~ ~ ~ 0.3 1','~ ~ ~ 0.42 1')

def custom(name,key,model,extra={}):
    return {"minecraft:custom_data":{key:1},"minecraft:item_model":"backrooms:"+model,
            "minecraft:item_name":json.dumps(name),**extra}
def snbt(v):
    if isinstance(v,dict): return '{'+','.join(f'{json.dumps(a) if ":" in a else a}:{snbt(b)}' for a,b in v.items())+'}'
    if isinstance(v,list): return '['+','.join(map(snbt,v))+']'
    if isinstance(v,bool): return '1b' if v else '0b'
    if isinstance(v,float): return f'{v}f'
    return json.dumps(v)
def comp(d): return ','.join(f'{k}={snbt(v)}' for k,v in d.items())
FL=custom("Flashlight","br_flashlight","flashlight",{"minecraft:max_stack_size":1,"minecraft:unbreakable":{"show_in_tooltip":False}})
# chalk is an invisible item frame that already holds an arrow: it goes on floors, walls and ceilings
CHALK=custom("Chalk","br_chalk","chalk",{"minecraft:entity_data":{"id":"minecraft:item_frame","Invisible":True,"ItemDropChance":0.0,
  "Tags":["br.chalk","br.newc"],"Item":{"id":"minecraft:flint","count":1,"components":{"minecraft:item_model":"backrooms:chalk_arrow"}}}})
BT=custom("Battery","br_battery","battery")
def has(key): return f'minecraft:custom_data~{{{key}:1}}|minecraft:custom_data~{{{key}:1b}}'   # 1b: found in a barrel before v8
give=lambda d,i='flint',n=1:f"give @s minecraft:{i}[{comp(d)}] {n}"
fn('kit',give(FL,'carrot_on_a_stick')+'\n'+give(BT)+'\n'+give(CHALK,'item_frame',16))
edit('fx/new_player','scoreboard players operation @s br.id = #next br.id\n','scoreboard players operation @s br.id = #next br.id\nscoreboard players set @s br.bat 2400\nscoreboard players set @s br.click 200\nfunction backrooms:kit\n')

def entry(item,w,lo=1,hi=1,comps=None,damage=None):
    f=[]
    if hi>1: f.append({"function":"minecraft:set_count","count":{"type":"minecraft:uniform","min":lo,"max":hi}})
    # JSON numbers in a loot table turn into bytes (1b) and no longer match the checks for 1: give them as SNBT text
    if comps: f.append({"function":"minecraft:set_components","components":{k:snbt(v) if k in ("minecraft:custom_data","minecraft:entity_data") else v for k,v in comps.items()}})
    if damage: f.append({"function":"minecraft:set_damage","damage":{"type":"minecraft:uniform","min":damage[0],"max":damage[1]}})
    return {"type":"minecraft:item","name":"minecraft:"+item,"weight":w,"functions":f}
j('loot_table/barrel',{"type":"minecraft:chest","pools":[{"rolls":{"type":"minecraft:uniform","min":2,"max":4},"entries":[
  entry('flint',20,1,2,BT),entry('carrot_on_a_stick',4,comps=FL),entry('item_frame',8,4,8,CHALK),
  entry('bread',14,1,3),entry('apple',8,1,2),entry('dried_kelp',8,2,5),entry('cooked_cod',6,1,2),
  entry('honey_bottle',5,comps={"minecraft:item_name":json.dumps("Almond Water")}),
  entry('wooden_sword',6,damage=(0.3,0.9)),entry('stone_sword',4,damage=(0.3,0.8)),entry('stone_axe',4,damage=(0.3,0.8)),
  entry('iron_sword',1,damage=(0.2,0.5)),
  entry('string',8,1,3),entry('paper',8,1,3)]}]})

# flashlight: a light block follows the spot you look at
edit('fx/tick','function backrooms:stalk/player\n','function backrooms:stalk/player\nfunction backrooms:light/player\nscoreboard players remove @s br.click 1\nexecute if score @s br.click matches ..0 run function backrooms:fx/softclick\n') if 'function backrooms:stalk/player\n' in open(NS+'/function/fx/tick.mcfunction').read() else None
FLP=f'*[{has("br_flashlight")}]'
fn('light/player',f"""
tag @s add br.me
scoreboard players operation #me br.m = @s br.id
scoreboard players set #on br.m 0
execute if items entity @s weapon.mainhand {FLP} run scoreboard players set #on br.m 1
execute if items entity @s weapon.offhand {FLP} run scoreboard players set #on br.m 1
execute if score #on br.m matches 1 if score @s br.bat matches ..0 run function backrooms:light/reload
execute if score @s br.bat matches ..0 run scoreboard players set #on br.m 0
execute if score #on br.m matches 1 run function backrooms:light/on
execute if score #on br.m matches 0 as @e[type=marker,tag=br.light] if score @s br.id = #me br.m at @s run function backrooms:light/remove
tag @s remove br.me
""")
fn('light/reload',"""
execute store result score #got br.m run clear @s *[minecraft:custom_data~{br_battery:1}|minecraft:custom_data~{br_battery:1b}] 1
execute if score #got br.m matches 1.. run scoreboard players set @s br.bat 2400
execute if score #got br.m matches 1.. run playsound minecraft:block.lever.click player @s ~ ~ ~ 0.6 1.4
execute if score #got br.m matches 0 run title @s actionbar {"text":"Battery empty","color":"red"}
""")
fn('light/on',"""
scoreboard players remove @s br.bat 1
scoreboard players operation #pct br.m = @s br.bat
scoreboard players operation #pct br.m /= #24 br.m
title @s actionbar [{"text":"Battery ","color":"gray"},{"score":{"name":"#pct","objective":"br.m"},"color":"yellow"},{"text":"%","color":"yellow"}]
scoreboard players set #len br.m 32
execute at @s anchored eyes positioned ^ ^ ^ run function backrooms:light/ray
""")
fn('light/ray',"""
scoreboard players remove #len br.m 1
execute if score #len br.m matches 1.. positioned ^ ^ ^0.5 if block ~ ~ ~ #backrooms:clear run return run function backrooms:light/ray
function backrooms:light/place
""")
j('tags/block/clear',{"values":["minecraft:air","minecraft:light","minecraft:cobweb"]})
fn('light/place',"""
scoreboard players set #same br.m 0
execute align xyz positioned ~0.5 ~0.5 ~0.5 as @e[type=marker,tag=br.light,distance=..0.2] if score @s br.id = #me br.m run scoreboard players set #same br.m 1
execute if score #same br.m matches 1 run return 1
execute as @e[type=marker,tag=br.light] if score @s br.id = #me br.m at @s run function backrooms:light/remove
execute unless block ~ ~ ~ minecraft:air run return fail
setblock ~ ~ ~ minecraft:light[level=15]
execute align xyz run summon marker ~0.5 ~0.5 ~0.5 {Tags:["br.light","br.newl"]}
scoreboard players operation @e[type=marker,tag=br.newl] br.id = #me br.m
tag @e[type=marker,tag=br.newl] remove br.newl
""")
fn('light/remove',"""
execute if block ~ ~ ~ minecraft:light run setblock ~ ~ ~ minecraft:air
kill @s
""")
fn('light/orphan',"""
scoreboard players operation #o br.m = @s br.id
scoreboard players set #owned br.m 0
execute as @a[distance=0..,gamemode=!spectator] if score @s br.id = #o br.m run scoreboard players set #owned br.m 1
execute if score #owned br.m matches 0 run function backrooms:light/remove
""")
edit('load','scoreboard objectives add br.click dummy\n','scoreboard objectives add br.click dummy\nscoreboard players set #24 br.m 24\n') if False else None
p=NS+'/function/load.mcfunction'; open(p,'a').write('scoreboard players set #24 br.m 24\n')

# soft low click now and then
fn('fx/softclick',"""
execute store result score @s br.click run random value 240..640
playsound backrooms:soft.click ambient @s ~ ~2 ~ 0.35 1
""")

# glowing eyes and the sound that makes you turn around
def eye(tag):
    return ('summon block_display ~ ~ ~ {Tags:["br.eye","br.newe","'+tag+'"],block_state:{Name:"minecraft:white_concrete"},brightness:{sky:15,block:15},'
            'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.07f,-0.034f,-0.01f],scale:[0.14f,0.068f,0.02f]}}')
p=NS+'/function/stalk/appear.mcfunction'
open(p,'a').write(eye('br.eye_l')+'\n'+eye('br.eye_r')+'\nscoreboard players operation @e[type=block_display,tag=br.newe] br.id = #me br.m\ntag @e[type=block_display,tag=br.newe] remove br.newe\nfunction backrooms:stalk/eyes\nplaysound backrooms:stalker.drop ambient @a[tag=br.me] ~ ~1 ~ 2 1\n')
fn('stalk/eyes',"""
execute rotated ~ 0 as @e[type=block_display,tag=br.eye_l] if score @s br.id = #me br.m run tp @s ^0.148 ^1.7 ^0.3 ~ ~
execute rotated ~ 0 as @e[type=block_display,tag=br.eye_r] if score @s br.id = #me br.m run tp @s ^-0.148 ^1.7 ^0.3 ~ ~
""")
edit('stalk/watch','feet\n','feet\nexecute at @s run function backrooms:stalk/eyes\n')
edit('stalk/vanish','kill @s\n','execute as @e[type=block_display,tag=br.eye] if score @s br.id = #me br.m run kill @s\nkill @s\n')
edit('stalk/cleanup','run kill @s\n','run function backrooms:stalk/remove\n')
fn('stalk/remove',"""
execute as @e[type=block_display,tag=br.eye] if score @s br.id = #o br.m run kill @s
kill @s
""")
edit('debug/stalker','kill @e[type=armor_stand,tag=br.stalker]\n','kill @e[type=armor_stand,tag=br.stalker]\nkill @e[type=block_display,tag=br.eye]\n')
edit('tick','execute as @a','execute as @e[type=marker,tag=br.light] at @s run function backrooms:light/orphan\nexecute as @a')

# resource pack: item art and the two new sounds
from PIL import Image, ImageDraw
def put_img(name,draw):
    im=Image.new('RGBA',(16,16)); draw(ImageDraw.Draw(im))
    os.makedirs(RP+'/assets/backrooms/textures/item',exist_ok=True); im.save(f'{RP}/assets/backrooms/textures/item/{name}.png')
    j_=lambda p,o:put(f'{RP}/assets/backrooms/{p}.json',o)
    j_('items/'+name,{"model":{"type":"minecraft:model","model":"backrooms:item/"+name}})
    j_('models/item/'+name,{"parent":"minecraft:item/handheld","textures":{"layer0":"backrooms:item/"+name}})
def torch(d):
    d.line((2,13,9,6),fill=(60,62,70,255),width=4); d.polygon([(8,3),(12,7),(14,5),(10,1)],fill=(120,124,134,255))
    d.line((11,2,13,4),fill=(255,240,150,255),width=2); d.point((6,9),fill=(200,60,50,255))
def batt(d):
    d.rectangle((5,3,10,14),fill=(70,72,80,255)); d.rectangle((5,3,10,7),fill=(210,160,50,255)); d.rectangle((7,1,8,2),fill=(190,190,195,255))
put_img('flashlight',torch); put_img('battery',batt)
snd=RP+'/assets/backrooms/sounds'
sound(['ffmpeg','-loglevel','error','-y','-i','table.mp3','-ac','1','-ar','44100','-c:a','libvorbis',snd+'/drop.ogg'])
make('softclick',"0.5*(random(0)-0.5)*exp(-220*t)+0.4*sin(2*PI*240*t)*exp(-90*t)",0.12,'lowpass=f=1400')
sj=json.load(open(RP+'/assets/backrooms/sounds.json'))
sj['stalker.drop']={"sounds":["backrooms:drop"]}; sj['soft.click']={"sounds":["backrooms:softclick"]}
put(RP+'/assets/backrooms/sounds.json',sj)
# ---------- v8: flashlight switch, chalk, explorers and journals, beacons, bolder Steve, bodies ----------
def add(n,s):
    with open(f'{NS}/function/{n}.mcfunction','a') as f: f.write(s.strip()+'\n')
edit('load','[Backrooms v7]','[Backrooms v8]')
edit('load','scoreboard objectives add br.cfg dummy\n','scoreboard objectives add br.cfg dummy\n'+''.join(f'scoreboard objectives add br.{n} {c}\n' for n,c in (
  ('on','dummy'),('use','minecraft.used:minecraft.carrot_on_a_stick'),('ucd','dummy'),('kit','dummy'),('bid','dummy'),('dead','deathCount'))))
add('load','\n'.join(f'execute unless score {h} br.cfg matches 0.. run scoreboard players set {h} br.cfg 0'
    for h in ['#setup','#epoch','#found','#lit','#lit0','#lit1','#lit2','#lit3'])+'''
scoreboard players set #16 br.m 16
scoreboard players set #-1 br.m -1
scoreboard players set #360 br.m 360
scoreboard players set #45 br.m 45
schedule function backrooms:second 20t replace''')
add('tick','''
execute as @a[scores={br.dead=1..}] run function backrooms:death/check
execute as @e[type=interaction,tag=br.click] if data entity @s interaction at @s run function backrooms:click
execute as @e[type=item_frame,tag=br.newc] at @s run function backrooms:chalk/new
execute as @e[type=item_frame,tag=br.chalk] unless data entity @s Item run kill @s
''')
fn('second','''
schedule function backrooms:second 20t replace
execute as @a if data entity @s Inventory[0] run function backrooms:light/old
scoreboard players add #pulse br.m 1
execute if score #pulse br.m matches 4.. run scoreboard players set #pulse br.m 0
execute as @e[type=marker,tag=br.site] unless score @s br.bid = #epoch br.cfg at @s run function backrooms:escape/old
execute if score #setup br.cfg matches 1 run function backrooms:escape/sites with storage backrooms:map
execute as @e[type=skeleton,tag=br.corpse,tag=!br.ok] run function backrooms:body/skeleton
''')
# what was right-clicked?
fn('click','''
execute on target run tag @s add br.who
data remove entity @s interaction
execute if entity @s[tag=br.beacon] run function backrooms:escape/touch
execute if entity @s[tag=br.body] run function backrooms:body/search
tag @a[tag=br.who] remove br.who
''')

# --- flashlight: right-click on, right-click off. The item counts its own right-clicks (carrot on a stick)
NEWFL=f"minecraft:carrot_on_a_stick[{comp(FL)}]"; OLDFL=f'minecraft:flint[{has("br_flashlight")}]'
SLOTS=[f'hotbar.{i}' for i in range(9)]+[f'inventory.{i}' for i in range(27)]+['weapon.offhand']
fn('light/old',f'''
# flashlights from v7 and older become the new kind, in the same slot
execute store result score #old br.m run clear @s {OLDFL} 0
execute if score #old br.m matches 1.. run function backrooms:light/replace
''')
fn('light/replace','\n'.join(f'execute if items entity @s {s} {OLDFL} run item replace entity @s {s} with {NEWFL}' for s in SLOTS)+f'''
execute store result score #old br.m run clear @s {OLDFL}
execute if score #old br.m matches 1.. run give @s {NEWFL}
''')
fn('light/player',f"""
tag @s add br.me
scoreboard players operation #me br.m = @s br.id
scoreboard players set #held br.m 0
execute if items entity @s weapon.mainhand {FLP} run scoreboard players set #held br.m 1
execute if items entity @s weapon.offhand {FLP} run scoreboard players set #held br.m 1
execute if score @s br.ucd matches 1.. run scoreboard players remove @s br.ucd 1
execute if score @s br.use matches 1.. run function backrooms:light/click
scoreboard players set #on br.m 0
execute if score #held br.m matches 1 if score @s br.on matches 1 run scoreboard players set #on br.m 1
execute if score #on br.m matches 1 if score @s br.bat matches ..0 run function backrooms:light/reload
execute if score #on br.m matches 1 run function backrooms:light/on
execute if score #on br.m matches 0 as @e[type=marker,tag=br.light] if score @s br.id = #me br.m at @s run function backrooms:light/remove
tag @s remove br.me
""")
# holding the button clicks every 4 ticks, so clicks closer than 6 ticks count as one
fn('light/click',"""
scoreboard players set @s br.use 0
execute if score @s br.ucd matches 1.. run return run scoreboard players set @s br.ucd 6
scoreboard players set @s br.ucd 6
execute unless score #held br.m matches 1 run return fail
execute if score @s br.on matches 1 run return run function backrooms:light/off
scoreboard players set @s br.on 1
playsound minecraft:block.lever.click player @a[distance=..12] ~ ~ ~ 0.5 1.6
""")
fn('light/off',"""
scoreboard players set @s br.on 0
title @s actionbar ""
playsound minecraft:block.lever.click player @a[distance=..12] ~ ~ ~ 0.5 1.2
""")
fn('light/reload',"""
execute store result score #got br.m run clear @s *[minecraft:custom_data~{br_battery:1}|minecraft:custom_data~{br_battery:1b}] 1
execute if score #got br.m matches 1.. run scoreboard players set @s br.bat 2400
execute if score #got br.m matches 1.. run return run playsound minecraft:block.lever.click player @s ~ ~ ~ 0.6 1.4
scoreboard players set @s br.on 0
scoreboard players set #on br.m 0
title @s actionbar {"text":"Battery empty","color":"red"}
playsound minecraft:block.lever.click player @s ~ ~ ~ 0.5 0.8
""")

# --- chalk: the arrow starts out pointing where you look; right-click a mark to turn it, hit it to rub it out
fn('chalk/new','''
tag @s remove br.newc
playsound minecraft:block.calcite.place player @a[distance=..12] ~ ~ ~ 0.6 1.6
execute unless data entity @s {Facing:1b} unless data entity @s {Facing:0b} run return 0
execute store result score #a br.m run data get entity @p[gamemode=!spectator] Rotation[0]
# floor: rotation 0 is north, then clockwise. Ceiling: rotation 0 is south, the other way round.
execute if data entity @s {Facing:1b} run scoreboard players add #a br.m 180
execute if data entity @s {Facing:0b} run scoreboard players operation #a br.m *= #-1 br.m
scoreboard players add #a br.m 22
scoreboard players operation #a br.m %= #360 br.m
scoreboard players operation #a br.m /= #45 br.m
execute store result entity @s ItemRotation byte 1 run scoreboard players get #a br.m
''')
fn('upgrade','scoreboard players set @s br.kit 8\n'+give(CHALK,'item_frame',16)+'''
tellraw @s {"text":"There is a piece of chalk in your pocket. Use it on a floor or a wall to leave an arrow.","color":"gray","italic":true}''')
edit('fx/new_player','function backrooms:kit\n','function backrooms:kit\nscoreboard players set @s br.kit 8\nscoreboard players set @s br.on 0\n')
add('fx/tick','execute unless score @s br.kit matches 8.. run function backrooms:upgrade\nexecute unless score #setup br.cfg matches 1 run function backrooms:escape/setup')

# --- where things are. Worked out once, the first time somebody enters the Backrooms, and kept in br.cfg and backrooms:map
C=journals.COLOURS; DIRS=['north','east','south','west']
O='scoreboard players operation'
fn('escape/setup','''
scoreboard players set #setup br.cfg 1
execute store result score #rx br.cfg run data get entity @s Pos[0]
execute store result score #rz br.cfg run data get entity @s Pos[2]
'''+''.join(f'''{O} #r{a} br.cfg /= #16 br.m
execute store result score #off br.m run random value 4..6
execute store result score #neg br.m run random value 0..1
execute if score #neg br.m matches 1 run {O} #off br.m *= #-1 br.m
{O} #r{a} br.cfg += #off br.m
{O} #r{a} br.cfg *= #16 br.m
execute store result storage backrooms:map r{a} int 1 run scoreboard players get #r{a} br.cfg
{O} #bell br.m = #r{a} br.cfg
scoreboard players add #bell br.m 8
execute store result storage backrooms:map bell_{a} int 1 run scoreboard players get #bell br.m
''' for a in 'xz')+'\n'.join(f'scoreboard players set #used{d} br.m 0' for d in range(4))+'\n'
 +'\n'.join(f'function backrooms:escape/place {{i:{i},c:"{c}"}}' for i,c in enumerate(C))+'''
data modify storage backrooms:map blue_x set from storage backrooms:map red_w
''')
# one beacon: a wing nobody else has, 5-8 chunks into it, then 2-4 chunks to one side
fn('escape/place','''
function backrooms:escape/pick_wing
execute store result score #f br.m run random value 5..8
execute store result score #s br.m run random value 2..4
execute store result score #t br.m run random value 0..1
scoreboard players operation #f br.m *= #16 br.m
scoreboard players operation #s br.m *= #16 br.m
$execute store result storage backrooms:map $(c)_f int 1 run scoreboard players get #f br.m
$execute store result storage backrooms:map $(c)_s int 1 run scoreboard players get #s br.m
'''+'\n'.join(f'$execute if score #d br.m matches {d} run data modify storage backrooms:map $(c)_w set value "{n}"' for d,n in enumerate(DIRS))+'''
execute store result score #ns br.m if score #d br.m matches 0
execute if score #d br.m matches 2 run scoreboard players set #ns br.m 1
$execute if score #ns br.m matches 1 if score #t br.m matches 0 run data modify storage backrooms:map $(c)_t set value "west"
$execute if score #ns br.m matches 1 if score #t br.m matches 1 run data modify storage backrooms:map $(c)_t set value "east"
$execute if score #ns br.m matches 0 if score #t br.m matches 0 run data modify storage backrooms:map $(c)_t set value "north"
$execute if score #ns br.m matches 0 if score #t br.m matches 1 run data modify storage backrooms:map $(c)_t set value "south"
# north and west are the negative directions
execute if score #d br.m matches 0 run scoreboard players operation #f br.m *= #-1 br.m
execute if score #d br.m matches 3 run scoreboard players operation #f br.m *= #-1 br.m
execute if score #t br.m matches 0 run scoreboard players operation #s br.m *= #-1 br.m
scoreboard players operation #px br.m = #rx br.cfg
scoreboard players operation #pz br.m = #rz br.cfg
execute if score #ns br.m matches 1 run scoreboard players operation #pz br.m += #f br.m
execute if score #ns br.m matches 1 run scoreboard players operation #px br.m += #s br.m
execute if score #ns br.m matches 0 run scoreboard players operation #px br.m += #f br.m
execute if score #ns br.m matches 0 run scoreboard players operation #pz br.m += #s br.m
$execute store result storage backrooms:map x$(i) int 1 run scoreboard players get #px br.m
$execute store result storage backrooms:map z$(i) int 1 run scoreboard players get #pz br.m
''')
fn('escape/pick_wing','execute store result score #d br.m run random value 0..3\n'
 +'\n'.join(f'execute if score #d br.m matches {d} if score #used{d} br.m matches 1 run return run function backrooms:escape/pick_wing' for d in range(4))+'\n'
 +'\n'.join(f'execute if score #d br.m matches {d} run scoreboard players set #used{d} br.m 1' for d in range(4)))

# --- the five special rooms. Each fills one chunk and is put in place when a player comes near,
# so they also appear in a level that was generated before v8, and come back if the level folder is deleted.
def grid_floor(): return {(x,0,z):'dripstone_block' if x%4==0 and z%4==0 else 'light_gray_terracotta' for x in R(16) for z in R(16)}
def shell(lights):
    c=grid_floor(); c.update({(x,y,z):'air' for x in R(16) for y in R(1,5) for z in R(16)}); c.update({(x,5,z):'mushroom_stem' for x in R(16) for z in R(16)})
    if lights: c.update({(x,5,z):'ochre_froglight' for x in (3,4,11,12) for z in (3,11)})
    return c
def ring(c,a,b,gaps,top):   # a square wall with doorways
    for x in R(a,b+1):
        for z in R(a,b+1):
            if x in (a,b) or z in (a,b):
                for y in R(1,5): c[(x,y,z)]='cut_sandstone' if y==1 else WALL
    for x,z in gaps:
        for y in R(1,top+1): c[(x,y,z)]='air'
def sign(word,colour='black'):
    f=lambda w:{"messages":[json.dumps(x) for x in ('',w,'','')],"color":colour,"has_glowing_text":B(1)}
    return {"id":"minecraft:sign","front_text":f(word),"back_text":f(''),"is_waxed":B(1)}
c=shell(True); ring(c,1,14,[(x,z) for x in R(6,10) for z in (1,14)]+[(x,z) for z in R(6,10) for x in (1,14)],3); data={}
for pos,facing,word in (((7,4,2),'south','NORTH'),((8,4,2),'south','WING'),((8,4,13),'north','SOUTH'),((7,4,13),'north','WING'),
                        ((13,4,7),'west','EAST'),((13,4,8),'west','WING'),((2,4,8),'east','WEST'),((2,4,7),'east','WING')):
    c[pos]=f'birch_wall_sign[facing={facing}]'; data[pos]=sign(word)
for x in R(5,11):
    c[(x,1,8)]='dark_oak_planks'
    for y in R(1,5):
        for z in (4,5): c[(x,y,z)]='cut_sandstone' if y==1 else WALL
SQUARE=[5,6,9,10]                      # the four dark squares, left to right: red, yellow, green, blue
for x in SQUARE: c[(x,3,5)]='gray_concrete'
c[(8,2,8)]='bell[attachment=floor,facing=south]'; c[(5,2,8)]='potted_dead_bush'; c[(7,1,7)]='oak_stairs[facing=south,half=bottom]'
template('reception',c,data=data,size=[16,6,16])
for n in C:
    c=shell(False); ring(c,3,12,[(x,z) for x in (7,8) for z in (3,12)]+[(x,8) for x in (3,12)],2)
    c[(8,1,8)]='polished_blackstone_bricks'; c[(8,2,8)]=n+'_stained_glass'
    for x,z in ((7,8),(9,8),(8,7),(8,9)): c[(x,1,z)]=n+'_carpet'
    c[(4,4,4)]=c[(11,4,11)]='cobweb'
    template('beacon_'+n,c,size=[16,6,16])

fn('escape/sites','$execute in backrooms:level0 positioned $(rx) 1 $(rz) if loaded ~ ~ ~ run function backrooms:escape/site {room:"reception"}\n'
 +'\n'.join(f'$execute in backrooms:level0 positioned $(x{i}) 1 $(z{i}) if loaded ~ ~ ~ run function backrooms:escape/site {{room:"{n}"}}\n'
            f'$execute if score #pulse br.m matches 0 in backrooms:level0 positioned $(x{i}) 1 $(z{i}) positioned ~8 ~1 ~8 run playsound minecraft:block.beacon.ambient ambient @a[distance=..30] ~ ~ ~ 1.8 0.6' for i,n in enumerate(C)))
fn('escape/site','''
scoreboard players set #ok br.m 0
execute as @e[type=marker,tag=br.site,distance=..1.5] if score @s br.bid = #epoch br.cfg run scoreboard players set #ok br.m 1
$execute if score #ok br.m matches 0 unless entity @a[dx=15,dy=6,dz=15] run function backrooms:escape/build/$(room)
$execute as @e[type=marker,tag=br.site,distance=..1.5] unless score @s br.seen = #lit br.cfg run function backrooms:escape/show/$(room)
''')
build='''
kill @e[type=marker,tag=br.site,distance=..1.5]
kill @e[type=painting,dx=15,dy=6,dz=15]
kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
kill @e[type=interaction,tag=br.beacon,dx=15,dy=6,dz=15]
place template backrooms:%s ~ ~ ~
summon marker ~ ~ ~ {Tags:["br.site","br.news"]}
'''
new='''scoreboard players operation @e[tag=br.news,distance=..24] br.bid = #epoch br.cfg
scoreboard players set @e[type=marker,tag=br.news,distance=..1.5] br.seen -1
tag @e[tag=br.news,distance=..24] remove br.news
'''
def glow(block,size,tag='br.glow'):   # a block drawn at full brightness, centred on where it is summoned
    return ('summon block_display ~ ~ ~ {Tags:["'+tag+'"],block_state:{Name:"minecraft:'+block+'"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],'
            f'translation:[{-size[0]/2}f,0f,{-size[2]/2}f],scale:[{size[0]}f,{size[1]}f,{size[2]}f]}}}}')
fn('escape/build/reception',build%'reception'+new)
fn('escape/show/reception','scoreboard players operation @s br.seen = #lit br.cfg\nkill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]\n'
 +'\n'.join(f'execute if score #lit{i} br.cfg matches 0 run setblock ~{x} ~3 ~5 minecraft:gray_concrete\nexecute if score #lit{i} br.cfg matches 1 run setblock ~{x} ~3 ~5 minecraft:{n}_concrete\n'
            f'execute if score #lit{i} br.cfg matches 1 positioned ~{x} ~2.95 ~5 run {glow(n+"_concrete",(1.02,1.1,1.02))}' for i,(n,x) in enumerate(zip(C,SQUARE)))
 +'\nexecute if score #lit br.cfg matches 4.. run function backrooms:escape/open_door')
fn('escape/open_door','''
fill ~6 ~1 ~4 ~9 ~4 ~4 minecraft:black_concrete
fill ~7 ~1 ~5 ~8 ~3 ~5 minecraft:air
fill ~7 ~ ~5 ~8 ~ ~5 minecraft:reinforced_deepslate
''')
for i,n in enumerate(C):
    fn('escape/build/'+n,build%('beacon_'+n)+f'summon interaction ~8 ~1 ~8 {{Tags:["br.click","br.beacon","br.c{i}","br.news"],width:1.3f,height:2.15f,response:1b}}\n'+new)
    fn('escape/show/'+n,f'scoreboard players operation @s br.seen = #lit br.cfg\nkill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]\n'
       f'execute if score #lit{i} br.cfg matches 0 run setblock ~8 ~1 ~8 minecraft:polished_blackstone_bricks\n'
       f'execute if score #lit{i} br.cfg matches 1 run setblock ~8 ~1 ~8 minecraft:beacon\n'
       f'execute if score #lit{i} br.cfg matches 1 positioned ~8 ~3 ~8 run {glow(n+"_stained_glass",(0.4,2.0,0.4))}')

# --- lighting a beacon. br.cfg #lit0..#lit3 and #lit are the server's memory
fn('escape/touch','''
execute unless score @s br.bid = #epoch br.cfg run return run kill @s
scoreboard players set #already br.m 0
'''+'\n'.join(f'execute if entity @s[tag=br.c{i}] if score #lit{i} br.cfg matches 1 run scoreboard players set #already br.m 1' for i in range(4))+'''
execute if score #already br.m matches 1 run return run tellraw @a[tag=br.who] {"text":"It is already burning. The glass is warm.","color":"gray","italic":true}
execute store result score #got br.m run clear @a[tag=br.who,limit=1] *[minecraft:custom_data~{br_battery:1}|minecraft:custom_data~{br_battery:1b}] 1
execute if score #got br.m matches 0 run playsound minecraft:block.dispenser.fail block @a[distance=..12] ~ ~ ~ 0.8 0.6
execute if score #got br.m matches 0 run return run tellraw @a[tag=br.who] {"text":"No power. There is a slot in the base, about the size of a battery.","color":"gray","italic":true}
'''+'\n'.join(f'execute if entity @s[tag=br.c{i}] run function backrooms:escape/light {{i:{i},name:"{n.upper()}",colour:"{n}"}}' for i,n in enumerate(C)))
fn('escape/light','''
$scoreboard players set #lit$(i) br.cfg 1
'''+f'{O} #lit br.cfg = #lit0 br.cfg\n'+'\n'.join(f'{O} #lit br.cfg += #lit{i} br.cfg' for i in (1,2,3))+'''
$tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},{"selector":"@a[tag=br.who]"}," lit the ",{"text":"$(name)","color":"$(colour)","bold":true}," beacon. (",{"score":{"name":"#lit","objective":"br.cfg"}},"/4)"]
execute if score #lit br.cfg matches ..3 run tellraw @a[predicate=backrooms:inside] {"text":"Somewhere behind you, somebody takes one step closer.","color":"dark_gray","italic":true}
execute if score #lit br.cfg matches 4.. run function backrooms:escape/all_lit
playsound minecraft:block.beacon.activate ambient @a ~ ~ ~ 3 0.7
execute as @a[predicate=backrooms:inside] at @s run playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 0.8
execute as @a[predicate=backrooms:inside] store result score @s br.stk run random value 60..240
function backrooms:escape/sites with storage backrooms:map
''')
fn('escape/all_lit','''
tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},{"text":"All four beacons are burning. In the Reception, behind the desk, a door is open.","color":"gold"}]
execute as @a[predicate=backrooms:inside] at @s run playsound minecraft:block.end_portal.spawn ambient @s ~ ~ ~ 0.6 0.5
''')
j('predicate/inside',{"condition":"minecraft:location_check","predicate":{"dimension":"backrooms:level0"}})
fn('escape/reset','''
# new beacon positions, all beacons off, journals start again. The next player inside decides where the centre is.
scoreboard players add #epoch br.cfg 1
scoreboard players set #setup br.cfg 0
scoreboard players set #found br.cfg 0
scoreboard players set #lit br.cfg 0
'''+'\n'.join(f'scoreboard players set #lit{i} br.cfg 0' for i in range(4))+'''
tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},"The beacons went out. The rooms have moved."]
''')

# a room left over from before a reset goes dark as soon as it is loaded: no beacon, no bell, door walled up
fn('escape/old','''
kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
kill @e[type=interaction,tag=br.beacon,dx=15,dy=6,dz=15]
execute if block ~8 ~1 ~8 minecraft:beacon run setblock ~8 ~1 ~8 minecraft:polished_blackstone_bricks
execute if block ~8 ~2 ~8 minecraft:bell run setblock ~8 ~2 ~8 minecraft:air
execute if block ~7 ~ ~5 minecraft:reinforced_deepslate run fill ~7 ~ ~5 ~8 ~3 ~5 minecraft:black_concrete
kill @s
''')

# --- PLACEHOLDER: the way to the next level
add('player/tick','execute if dimension backrooms:level0 unless score @s br.cd matches 1.. if block ~ ~-0.5 ~ minecraft:reinforced_deepslate run function backrooms:next_level/enter')
fn('next_level/enter','''
# =====================================================================
# PLACEHOLDER: the next level goes here.
# Runs as and at a player who steps through the door behind the Reception
# desk, once all four beacons are lit.
# When the next dimension exists (data/backrooms/dimension/level1.json),
# replace everything below with something like:
#   scoreboard players set @s br.cd 100
#   execute in backrooms:level1 run tp @s 0 2 0
# =====================================================================
scoreboard players set @s br.cd 60
effect give @s minecraft:blindness 2 0 true
title @s times 10 50 20
title @s subtitle {"text":"This level is not built yet.","color":"gray"}
title @s title {"text":"LEVEL 1","color":"yellow"}
playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 0.6
tp @s ~ ~ ~3
''')

# --- dead explorers
J=journals.JOURNALS; journals.check()
j('loot_table/explorer',{"type":"minecraft:chest","pools":[
  {"rolls":1,"entries":[entry('flint',1,1,2,BT)]},
  {"rolls":{"type":"minecraft:uniform","min":2,"max":3},"entries":[
    entry('item_frame',8,4,10,CHALK),entry('carrot_on_a_stick',2,comps=FL),
    entry('bread',8,1,2),entry('dried_kelp',6,2,5),entry('apple',5),entry('honey_bottle',6,comps={"minecraft:item_name":json.dumps("Almond Water")}),
    entry('string',4,1,3),entry('paper',4,1,3),entry('wooden_sword',3,damage=(0.1,0.5)),entry('stone_axe',2,damage=(0.1,0.5)),entry('iron_sword',1,damage=(0.1,0.4))]}]})
fn('body/skeleton','tag @s add br.ok\nitem replace entity @s weapon.mainhand with air\nitem replace entity @s weapon.offhand with air')
fn('body/search',f'''
playsound minecraft:item.armor.equip_leather player @a[distance=..12] ~ ~ ~ 1 0.6
execute if entity @s[tag=br.player] run return run function backrooms:body/player
# the first {len(J)} bodies found on this server are the {len(J)} explorers, in order; after that, some carry a torn copy
execute if score #found br.cfg matches ..{len(J)} run scoreboard players add #found br.cfg 1
scoreboard players operation #j br.m = #found br.cfg
scoreboard players set #gen br.m 0
execute if score #found br.cfg matches {len(J)+1}.. run function backrooms:body/copy
'''+'\n'.join(f'execute if score #j br.m matches {i} facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j{i} with storage backrooms:map' for i in range(1,len(J)+1))+'''
execute if score #j br.m matches 0 run tellraw @a[tag=br.who] {"text":"You search the body. No name. No papers.","color":"gray","italic":true}
execute facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run loot spawn ~ ~0.6 ~ loot backrooms:explorer
kill @s
''')
fn('body/copy',f'''
scoreboard players set #gen br.m 3
execute store result score #j br.m run random value 1..{len(J)*2}
execute if score #j br.m matches {len(J)+1}.. run scoreboard players set #j br.m 0
''')
q=lambda s:"'"+s.replace('\\','\\\\').replace("'","\\'")+"'"
for i,b in enumerate(J,1):
    book=lambda gen:('$summon item ~ ~0.6 ~ {PickupDelay:10,Age:-32768s,Item:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:'+q(b['title'])+',author:'+q(b['author'])+f',generation:{gen},pages:['
        +','.join(q(json.dumps(p)) for p in b['pages'])+']}}}}')
    s=f'''execute if score #j br.m matches {i} if score #gen br.m matches 0 run tellraw @a[tag=br.who] {json.dumps(["",{"text":"You search the body. The name tag says ","color":"gray","italic":True},{"text":b['author'],"color":"white"},{"text":f", {b['role']}.","color":"gray","italic":True}])}
execute if score #gen br.m matches 3 run tellraw @a[tag=br.who] {json.dumps({"text":f"You search the body. In a pocket: a torn copy of a journal. {b['author']} wrote it.","color":"gray","italic":True})}
$execute if score #gen br.m matches 0 run {book(0)[1:]}
$execute if score #gen br.m matches 3 run {book(3)[1:]}
'''
    if b['author']=='Ines Moreau':
        s+='''$summon item ~ ~0.6 ~ {PickupDelay:10,Age:-32768s,Item:{id:"minecraft:compass",count:1,components:{"minecraft:custom_name":'{"text":"Ines\\'s Compass","italic":false}',"minecraft:lodestone_tracker":{target:{dimension:"backrooms:level0",pos:[I;$(bell_x),3,$(bell_z)]},tracked:false}}}}\n'''
    if b['author']=='Corin Vale':
        s+='execute if score #gen br.m matches 0 run summon item ~ ~0.6 ~ {PickupDelay:10,Age:-32768s,Item:{id:"minecraft:flint",count:5,components:{'+','.join(f'{json.dumps(k)}:{snbt(v)}' for k,v in BT.items())+'}}}\n'
    # the game refuses a $ line that has nothing to fill in
    fn(f'journal/j{i}','\n'.join(l[1:] if l[:1]=='$' and '$(' not in l else l for l in s.split('\n')))

# --- a player who dies in the Backrooms leaves a body that holds everything they dropped
fn('death/check','''
scoreboard players set @s br.dead 0
execute unless data entity @s {LastDeathLocation:{dimension:"backrooms:level0"}} run return 0
'''+'\n'.join(f'execute store result storage backrooms:tmp d{a} int 1 run data get entity @s LastDeathLocation.pos[{i}]' for i,a in enumerate('xyz'))+'''
tag @s add br.victim
scoreboard players set @s br.on 0
function backrooms:death/at with storage backrooms:tmp
tag @s remove br.victim
''')
fn('death/at','$execute in backrooms:level0 positioned $(dx) $(dy) $(dz) if loaded ~ ~ ~ run function backrooms:death/body')
# only the drops of a death have a pickup delay of 40 and no thrower. Each item moves into the body in one step:
# the entity is removed only if the copy worked, so nothing can be lost or doubled.
fn('death/body','''
summon marker ~ ~ ~ {Tags:["br.pack","br.fresh"],data:{items:[]}}
execute as @e[type=item,distance=..5] run function backrooms:death/collect
function backrooms:death/fall
''')
fn('death/collect','''
execute store result score #pd br.m run data get entity @s PickupDelay
execute unless score #pd br.m matches 30..40 run return 0
execute if data entity @s Thrower run return 0
execute store success score #ok br.m run data modify entity @e[type=marker,tag=br.fresh,limit=1] data.items append from entity @s Item
execute if score #ok br.m matches 1 run kill @s
''')
# the body lies on the floor even if the player died in mid-air
fn('death/fall',f'''
execute if block ~ ~-1 ~ #backrooms:clear if entity @e[type=marker,tag=br.fresh,distance=..12] positioned ~ ~-1 ~ run return run function backrooms:death/fall
tp @e[type=marker,tag=br.fresh] ~ ~ ~
summon armor_stand ~ ~-0.6 ~ {{Tags:["br.corpse","br.fresh"],Invulnerable:1b,NoGravity:1b,Marker:1b,ShowArms:1b,NoBasePlate:1b,DisabledSlots:4144959,ArmorItems:[{item('leather_boots',0x2B2B2B)},{item('leather_leggings',0x33363F)},{item('leather_chestplate',0x5A4A3A)},{{}}],Pose:{{Head:[38f,0f,9f],LeftLeg:[-88f,-14f,0f],RightLeg:[-90f,11f,0f],LeftArm:[-24f,0f,-10f],RightArm:[-12f,0f,12f]}}}}
loot replace entity @e[type=armor_stand,tag=br.fresh,limit=1] armor.head loot backrooms:head
execute rotated as @s rotated ~ 0 as @e[type=armor_stand,tag=br.fresh] run tp @s ~ ~-0.6 ~ ~ ~
setblock ~ ~ ~ {dust.replace('[','[').replace('redstone_wire','minecraft:redstone_wire')} keep
execute if data entity @e[type=marker,tag=br.fresh,limit=1] data.items[0] run summon interaction ~ ~ ~ {{Tags:["br.click","br.body","br.player"],width:1.1f,height:1.25f,response:1b}}
execute unless data entity @e[type=marker,tag=br.fresh,limit=1] data.items[0] run kill @e[type=marker,tag=br.fresh]
tag @e[tag=br.fresh] remove br.fresh
''')
j('loot_table/head',{"type":"minecraft:generic","pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":"minecraft:player_head","functions":[{"function":"minecraft:fill_player_head","entity":"this"}]}]}]})
fn('body/player','''
tag @e[type=marker,tag=br.pack,distance=..1.5,sort=nearest,limit=1] add br.open
tellraw @a[tag=br.who] ["",{"text":"You go through the pockets of ","color":"gray","italic":true},{"nbt":"ArmorItems[3].components.\\"minecraft:profile\\".name","entity":"@e[type=armor_stand,tag=br.corpse,sort=nearest,limit=1]"},{"text":".","color":"gray","italic":true}]
# things land in front of the body, on the side of the player
execute facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:body/spill
execute unless data entity @e[type=marker,tag=br.open,limit=1] data.items[0] run kill @e[type=marker,tag=br.open]
tag @e[type=marker,tag=br.open] remove br.open
execute unless entity @e[type=marker,tag=br.pack,distance=..1.5] run kill @s
''')
# one item at a time, out of the body and onto the floor; they never despawn
fn('body/spill','''
execute unless data entity @e[type=marker,tag=br.open,limit=1] data.items[0] run return 0
summon item ~ ~0.6 ~ {Tags:["br.spill"],PickupDelay:10,Age:-32768s,Item:{id:"minecraft:structure_void",count:1,components:{"minecraft:custom_data":{br_tmp:1}}}}
execute store success score #ok br.m run data modify entity @e[type=item,tag=br.spill,limit=1] Item set from entity @e[type=marker,tag=br.open,limit=1] data.items[0]
execute if score #ok br.m matches 0 run return run kill @e[type=item,tag=br.spill]
data remove entity @e[type=marker,tag=br.open,limit=1] data.items[0]
tag @e[type=item,tag=br.spill] remove br.spill
function backrooms:body/spill
''')

# --- Steve: each lit beacon brings him closer and makes him come back sooner
BOLD=[('9..28',22,6,(500,1400)),('8..24',20,5,(380,1050)),('7..20',17,4.2,(280,780)),('6..16',14,3.4,(200,560)),('5..12',11,2.6,(120,380))]
per=lambda f:''.join(f'execute if score #lit br.cfg matches {n} '+f(*b)+'\n' for n,b in enumerate(BOLD))
# he likes a wall behind him. But the closer he has to be, the fewer walls there are: once a beacon burns, after 5 s without
# a good wall he dares to stand in the open (br.stk goes below 0 while he is looking for a place)
edit('stalk/good_spot','execute if score #wall br.m matches 0 run return fail\n','execute if score #wall br.m matches 0 unless score #lit br.cfg matches 1.. run return fail\nexecute if score #wall br.m matches 0 if score @a[tag=br.me,limit=1] br.stk matches -99.. run return fail\n')
edit('stalk/good_spot','execute unless entity @a[tag=br.me,distance=9..28] run return fail\n',per(lambda d,r,v,t:f'unless entity @a[tag=br.me,distance={d}] run return fail'))
edit('stalk/try','spreadplayers ~ ~ 0 22 under 6 false @e[type=armor_stand,tag=br.probe]\n',per(lambda d,r,v,t:f'run spreadplayers ~ ~ 0 {r} under 6 false @e[type=armor_stand,tag=br.probe]'))
edit('stalk/watch','execute if entity @a[distance=..6,gamemode=!spectator] run return run function backrooms:stalk/vanish\n',per(lambda d,r,v,t:f'if entity @a[distance=..{v},gamemode=!spectator] run return run function backrooms:stalk/vanish'))
edit('stalk/vanish','execute store result score @a[tag=br.me] br.stk run random value 500..1400\n',per(lambda d,r,v,t:f'store result score @a[tag=br.me] br.stk run random value {t[0]}..{t[1]}'))

# --- test commands
fn('debug/map','''
execute unless score #setup br.cfg matches 1 run return run tellraw @s "Nobody has entered the Backrooms yet."
tellraw @s ["Beacons lit: ",{"score":{"name":"#lit","objective":"br.cfg"}},"/4, explorers found: ",{"score":{"name":"#found","objective":"br.cfg"}}]
function backrooms:debug/map_lines with storage backrooms:map''')
fn('debug/map_lines','$tellraw @s "Reception bell: $(bell_x) 3 $(bell_z)"\n'+'\n'.join(f'$tellraw @s {{"text":"{n.upper()}: $({n}_f) $({n}_w), then $({n}_s) $({n}_t). Room corner: $(x{i}) $(z{i})","color":"{n}"}}' for i,n in enumerate(C)))
for n,x,z in [('reception','rx','rz')]+[(n,f'x{i}',f'z{i}') for i,n in enumerate(C)]:
    fn('debug/goto_'+n,f'function backrooms:debug/goto/{n} with storage backrooms:map')
    fn('debug/goto/'+n,f'$execute in backrooms:level0 positioned $({x}) 2 $({z}) run tp @s ~ ~ ~-2 0 0')
fn('debug/battery',give(BT,n=4))
fn('debug/body','place template backrooms:body_sit_a ~-1 ~ ~2')
fn('debug/journals','scoreboard players set #gen br.m 0\n'+'\n'.join(f'scoreboard players set #j br.m {i}\nfunction backrooms:journal/j{i} with storage backrooms:map' for i in range(1,len(J)+1)))

def chalk(d):
    d.polygon([(3,11),(10,4),(12,6),(5,13)],fill=(236,236,228,255)); d.line((3,11,5,13),fill=(190,190,182,255)); d.line((10,4,12,6),fill=(255,255,250,255))
def arrow(d):   # points up; a little uneven, like a real chalk mark
    w=(238,238,230,235)
    d.line((7,14,7,3),fill=w); d.line((8,13,8,2),fill=w); d.line((3,7,7,3),fill=w); d.line((3,6,7,2),fill=w); d.line((12,7,8,3),fill=w); d.line((11,5,8,2),fill=w)
    for p in ((7,9),(8,5),(4,6),(7,13)): d.point(p,fill=(238,238,230,90))
put_img('chalk',chalk); put_img('chalk_arrow',arrow)
put(f'{RP}/assets/backrooms/models/item/chalk_arrow.json',{"gui_light":"front","textures":{"a":"backrooms:item/chalk_arrow","particle":"backrooms:item/chalk_arrow"},
  # readable on the yellow walls and in the dark zones; the two faces stand just off the wall, or they would flicker
  "elements":[{"from":[0,0,5],"to":[16,16,11],"shade":False,"light_emission":9,"faces":{"south":{"uv":[0,0,16,16],"texture":"#a"},"north":{"uv":[16,0,0,16],"texture":"#a"}}}],
  "display":{"fixed":{"rotation":[0,180,0],"scale":[1.6,1.6,0.1]}}})
put(RP+'/pack.mcmeta',{"pack":{"pack_format":46,"description":"Backrooms Mode sounds and items"}})

for d,z in ((DP,'backrooms_datapack.zip'),(RP,'ressources.zip')):
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for r,_,fs in os.walk(d):
            for x in fs:
                if not x.endswith('.zip'): f.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),d))
