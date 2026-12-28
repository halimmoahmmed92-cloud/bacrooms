execute store result score @s br.ox run data get entity @s Pos[0]
execute store result score @s br.oy run data get entity @s Pos[1]
execute store result score @s br.oz run data get entity @s Pos[2]
scoreboard players set @s br.cd 100
playsound minecraft:block.portal.travel ambient @s ~ ~ ~ 0.4 0.5
effect give @s minecraft:blindness 2 0 true
execute in backrooms:level0 run tp @s ~ 2 ~
execute at @s run spreadplayers ~ ~ 0 8 under 6 false @s
title @s actionbar {"text":"You slipped through the floor...","color":"yellow"}
