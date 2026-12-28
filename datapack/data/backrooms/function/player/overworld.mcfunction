execute store result score #x br.m run data get entity @s Pos[0]
execute store result score #z br.m run data get entity @s Pos[2]
execute if score @s br.x = #x br.m if score @s br.z = #z br.m run return 0
scoreboard players operation @s br.x = #x br.m
scoreboard players operation @s br.z = #z br.m
function backrooms:math/split
execute if function backrooms:math/is_portal run function backrooms:player/enter
