execute store result score #gx br.m run data get entity @s Pos[0]
execute store result score #gz br.m run data get entity @s Pos[2]
scoreboard players operation #gx br.m /= #8 br.m
scoreboard players operation #gz br.m /= #8 br.m
scoreboard players operation #gx br.m *= #8 br.m
scoreboard players operation #gz br.m *= #8 br.m
execute store result storage backrooms:tmp gx int 1 run scoreboard players get #gx br.m
execute store result storage backrooms:tmp gz int 1 run scoreboard players get #gz br.m
function backrooms:fx/flicker_at with storage backrooms:tmp
