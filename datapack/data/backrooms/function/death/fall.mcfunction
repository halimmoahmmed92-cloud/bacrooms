execute if block ~ ~-1 ~ #backrooms:clear if entity @e[type=marker,tag=br.fresh,distance=..12] positioned ~ ~-1 ~ run return run function backrooms:death/fall
tp @e[type=marker,tag=br.fresh] ~ ~ ~
summon armor_stand ~ ~-0.6 ~ {Tags:["br.corpse","br.fresh"],Invulnerable:1b,NoGravity:1b,Marker:1b,ShowArms:1b,NoBasePlate:1b,DisabledSlots:4144959,ArmorItems:[{id:"minecraft:leather_boots",count:1,components:{"minecraft:dyed_color":{rgb:2829099}}},{id:"minecraft:leather_leggings",count:1,components:{"minecraft:dyed_color":{rgb:3356223}}},{id:"minecraft:leather_chestplate",count:1,components:{"minecraft:dyed_color":{rgb:5917242}}},{}],Pose:{Head:[38f,0f,9f],LeftLeg:[-88f,-14f,0f],RightLeg:[-90f,11f,0f],LeftArm:[-24f,0f,-10f],RightArm:[-12f,0f,12f]}}
loot replace entity @e[type=armor_stand,tag=br.fresh,limit=1] armor.head loot backrooms:head
execute rotated as @s rotated ~ 0 as @e[type=armor_stand,tag=br.fresh] run tp @s ~ ~-0.6 ~ ~ ~
setblock ~ ~ ~ minecraft:redstone_wire[north=none,south=none,east=none,west=none,power=0] keep
execute if data entity @e[type=marker,tag=br.fresh,limit=1] data.items[0] run summon interaction ~ ~ ~ {Tags:["br.click","br.body","br.player"],width:1.1f,height:1.25f,response:1b}
execute unless data entity @e[type=marker,tag=br.fresh,limit=1] data.items[0] run kill @e[type=marker,tag=br.fresh]
tag @e[tag=br.fresh] remove br.fresh
