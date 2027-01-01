execute unless data entity @e[type=marker,tag=br.open,limit=1] data.items[0] run return 0
summon item ~ ~0.6 ~ {Tags:["br.spill"],PickupDelay:10,Age:-32768s,Item:{id:"minecraft:structure_void",count:1,components:{"minecraft:custom_data":{br_tmp:1}}}}
execute store success score #ok br.m run data modify entity @e[type=item,tag=br.spill,limit=1] Item set from entity @e[type=marker,tag=br.open,limit=1] data.items[0]
execute if score #ok br.m matches 0 run return run kill @e[type=item,tag=br.spill]
data remove entity @e[type=marker,tag=br.open,limit=1] data.items[0]
tag @e[type=item,tag=br.spill] remove br.spill
function backrooms:body/spill
