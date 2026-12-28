import json, os, gzip, struct, zipfile, shutil, subprocess
DP='datapack'; RP='resourcepack'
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
j('dimension_type/level0',{"ambient_light":0.1,"bed_works":False,"coordinate_scale":1.0,"effects":"minecraft:the_nether",
 "fixed_time":6000,"has_ceiling":True,"has_raids":False,"has_skylight":False,"height":32,"logical_height":32,"min_y":0,
 "infiniburn":"#minecraft:infiniburn_overworld","monster_spawn_block_light_limit":0,"monster_spawn_light_level":0,
 "natural":False,"piglin_safe":False,"respawn_anchor_works":False,"ultrawarm":False})
def L(b,h): return {"block":"minecraft:"+b,"height":h}
j('dimension/level0',{"type":"backrooms:level0","generator":{"type":"minecraft:flat","settings":{
 "biome":"backrooms:level0","features":True,"lakes":False,
 "layers":[L('bedrock',1),L('sponge',1),L('air',4),L('smooth_sandstone',1),L('bedrock',1)],
 "structure_overrides":["backrooms:office","backrooms:clutter","backrooms:leaks","backrooms:exits"]}}})
j('worldgen/biome/level0',{"carvers":[],"downfall":0.0,"temperature":0.8,"has_precipitation":False,
 "effects":{"fog_color":0xA8A078,"sky_color":0xA8A078,"water_color":4159204,"water_fog_color":329011,
   "music_volume":0.0,"ambient_sound":{"sound_id":"backrooms:ambient.hum"},
   "mood_sound":{"block_search_extent":8,"offset":2.0,"sound":"minecraft:ambient.cave","tick_delay":6000}},
 "features":[[]]*9+[["backrooms:damp","backrooms:lights_a","backrooms:lights_b"]],
 "spawn_costs":{},"spawners":{k:[] for k in ["ambient","axolotls","creature","misc","monster","underground_water_creature","water_ambient","water_creature"]}})
def S(b): return {"type":"minecraft:simple_state_provider","state":{"Name":"minecraft:"+b}}
def M(b): return {"type":"minecraft:matching_blocks","blocks":"minecraft:"+b}
def disk(target,state,r,hh): return {"type":"minecraft:disk","config":{"half_height":hh,"radius":r,"target":M(target),
   "state_provider":{"fallback":S(state),"rules":[]}}}
def Y(y): return {"type":"minecraft:height_range","height":{"type":"minecraft:constant","value":{"absolute":y}}}
def OFF(n): return {"type":"minecraft:random_offset","xz_spread":n,"y_spread":0}
j('worldgen/configured_feature/damp',disk('sponge','wet_sponge',{"type":"minecraft:uniform","min_inclusive":2,"max_inclusive":4},0))
j('worldgen/placed_feature/damp',{"feature":"backrooms:damp","placement":[{"type":"minecraft:count","count":2},{"type":"minecraft:in_square"},Y(1)]})
def seg(n,b): return {"height":n,"provider":S(b)}
def W(name,w,props=None):
    d={"Name":"minecraft:"+name}
    if props: d["Properties"]=props
    return {"data":d,"weight":w}
PANEL={"type":"minecraft:weighted_state_provider","entries":[W('ochre_froglight',92),W('gray_concrete',4),W('redstone_lamp',4,{"lit":"true"})]}
j('worldgen/configured_feature/lights',{"type":"minecraft:block_column","config":{"direction":"east",
 "allowed_placement":{"type":"minecraft:true"},"prioritize_tip":False,
 "layers":[{"height":2,"provider":PANEL},seg(6,'smooth_sandstone'),{"height":2,"provider":PANEL}]}})
for n,off in (('a',3),('b',11)):
    j(f'worldgen/placed_feature/lights_{n}',{"feature":"backrooms:lights","placement":[Y(6),OFF(off)]})

# ---------- structures ----------
class B(int): pass
class D(float): pass
def nbt(v):
    if isinstance(v,B): return 1,struct.pack('>b',v)
    if isinstance(v,D): return 6,struct.pack('>d',v)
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
        blocks.append(e)
    root={"DataVersion":4189,"size":size,"palette":[state(n) for n in names],"blocks":blocks,"entities":list(entities)}
    os.makedirs(NS+'/structure',exist_ok=True)
    with gzip.GzipFile(f'{NS}/structure/{name}.nbt','wb',mtime=0) as f: f.write(b'\x0a\x00\x00'+nbt(root)[1])
WALL,CUBE,COL='stripped_bamboo_block','stripped_birch_wood','smooth_sandstone'
def box(c,xs,zs,h,b):
    for x in xs:
        for z in zs:
            for y in range(h): c[(x,y,z)]=b
def module(name,*parts):
    c={}
    for xs,zs,h,b in parts: box(c,xs,zs,h,b)
    template(name,c,size=[16,4,16])
R=range
# full walls are 4 high (floor to ceiling); cubicle dividers are 2 high
module('partition',(R(0,6),[7],4,WALL),(R(9,16),[7],4,WALL))
module('corner',(R(2,13),[2],4,WALL),([2],R(3,11),4,WALL))
module('tee',(R(0,16),[8],4,WALL),([8],R(2,8),4,WALL))
module('cubicles',(R(2,14),[7],2,CUBE),([2],R(3,12),2,CUBE),([7],R(3,12),2,CUBE),([13],R(3,12),2,CUBE))
module('columns',*[([x,x+1],[z,z+1],4,COL) for x in (3,11) for z in (3,11)])
module('room',(R(3,13),[3],4,WALL),([3],R(4,12),4,WALL),([12],R(4,12),4,WALL),(R(3,6),[12],4,WALL),(R(10,13),[12],4,WALL))
module('open',([7],[7],4,COL))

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
structure('office',[('partition',3),('corner',3),('tee',2),('cubicles',3),('columns',3),('room',1),('open',4)],2,1,0,918273,'surface_structures')
structure('clutter',[('chair',1),('desk',2),('exit_sign',1)],2,7,3,246810,'underground_decoration')
structure('leaks',[('leak',1)],1,4,2,135791,'top_layer_modification')
structure('exits',[('exit',1)],1,14,6,564738,'top_layer_modification')

# ---------- soundscape, flicker, drips, mimic footsteps ----------
fn('fx/setup','\n'.join(f'scoreboard objectives add br.{n} dummy' for n in ['snd','step','id','life'])+'\nscoreboard players set #8 br.m 8')
fn('fx/tick','''
execute unless score @s br.id matches 1.. run function backrooms:fx/new_player
scoreboard players remove @s br.snd 1
execute if score @s br.snd matches ..0 run function backrooms:fx/sound
scoreboard players remove @s br.step 1
execute if score @s br.step matches ..0 run function backrooms:fx/steps_start
function backrooms:fx/steps_run
execute if predicate backrooms:chance/flicker run function backrooms:fx/flicker
execute at @e[type=marker,tag=br.drip,distance=..20] if predicate backrooms:chance/drip run function backrooms:fx/drip
''')
fn('fx/new_player','''
scoreboard players add #next br.id 1
scoreboard players operation @s br.id = #next br.id
execute store result score @s br.snd run random value 100..300
execute store result score @s br.step run random value 1200..2400
''')
fn('fx/sound','''
execute store result score @s br.snd run random value 160..600
execute store result score #r br.m run random value 1..4
execute store result score #d br.m run random value 1..4
execute if score #d br.m matches 1 positioned ~9 ~2 ~3 run function backrooms:fx/pick
execute if score #d br.m matches 2 positioned ~-8 ~2 ~-5 run function backrooms:fx/pick
execute if score #d br.m matches 3 positioned ~4 ~1 ~-10 run function backrooms:fx/pick
execute if score #d br.m matches 4 positioned ~-3 ~1 ~9 run function backrooms:fx/pick
''')
fn('fx/pick','''
execute if score #r br.m matches 1 run playsound backrooms:static.pop ambient @s ~ ~ ~ 1 1
execute if score #r br.m matches 2 run playsound backrooms:ballast.buzz ambient @s ~ ~ ~ 1 1
execute if score #r br.m matches 3 run playsound backrooms:wall.scratch ambient @s ~ ~ ~ 0.8 0.9
execute if score #r br.m matches 4 run playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 1
''')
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
playsound backrooms:static.click block @s ~ ~ ~ 0.7 1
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
execute if score #p br.m matches 0 facing entity @p[tag=br.me] feet rotated ~ 0 run tp @s ^ ^ ^0.8
execute if score #p br.m matches 0 at @s run playsound minecraft:block.wool.step ambient @p[tag=br.me] ~ ~ ~ 1.6 0.8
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
 'drone':("0.45*sin(2*PI*43*t)+0.3*sin(2*PI*46*t)+0.15*sin(2*PI*65*t)",9,'afade=t=in:d=3,afade=t=out:st=5:d=4')}
for n,(expr,dur,filt) in SOUNDS.items():
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',f"aevalsrc='{expr}':d={dur}:s=44100",
      '-af',filt,'-c:a','libvorbis',f'{RP}/assets/backrooms/sounds/{n}.ogg'],check=True)
put(RP+'/assets/backrooms/sounds.json',{e:{"sounds":[{"name":"backrooms:"+f}]} for e,f in
  {'ambient.hum':'hum','static.pop':'pop','static.click':'click','ballast.buzz':'buzz','wall.scratch':'scratch','deep.drone':'drone'}.items()})
for d,z in ((DP,'backrooms_datapack.zip'),(RP,'backrooms_sounds.zip')):
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for r,_,fs in os.walk(d):
            for x in fs: f.write(os.path.join(r,x),os.path.relpath(os.path.join(r,x),d))
