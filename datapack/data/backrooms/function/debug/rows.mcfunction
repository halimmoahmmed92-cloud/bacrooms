scoreboard players set #lx br.m 0
function backrooms:debug/row
scoreboard players add #lz br.m 1
execute if score #lz br.m matches ..9 positioned ~ ~ ~1 run function backrooms:debug/rows
