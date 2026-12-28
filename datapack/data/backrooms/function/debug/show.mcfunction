execute unless dimension minecraft:overworld run return fail
execute store result score #x br.m run data get entity @s Pos[0]
execute store result score #z br.m run data get entity @s Pos[2]
function backrooms:math/split
scoreboard players operation #sx br.m = #lx br.m
scoreboard players operation #sz br.m = #lz br.m
execute at @s align xyz positioned ~0.5 ~0.2 ~0.5 run function backrooms:debug/back_x
