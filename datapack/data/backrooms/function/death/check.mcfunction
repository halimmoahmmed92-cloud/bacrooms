scoreboard players set @s br.dead 0
execute unless data entity @s {LastDeathLocation:{dimension:"backrooms:level0"}} run return 0
execute store result storage backrooms:tmp dx int 1 run data get entity @s LastDeathLocation.pos[0]
execute store result storage backrooms:tmp dy int 1 run data get entity @s LastDeathLocation.pos[1]
execute store result storage backrooms:tmp dz int 1 run data get entity @s LastDeathLocation.pos[2]
tag @s add br.victim
scoreboard players set @s br.on 0
function backrooms:death/at with storage backrooms:tmp
tag @s remove br.victim
