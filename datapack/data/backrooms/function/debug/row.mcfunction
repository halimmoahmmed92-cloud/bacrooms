execute if function backrooms:math/is_portal run particle minecraft:dust{color:[1.0,0.0,0.0],scale:2.0} ~ ~ ~ 0 0 0 0 10 force @s
scoreboard players add #lx br.m 1
execute if score #lx br.m matches ..9 positioned ~1 ~ ~ run function backrooms:debug/row
