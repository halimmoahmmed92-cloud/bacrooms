execute if score #dir br.m matches 0 at @s anchored eyes positioned ^ ^ ^ rotated 0 0 positioned ^ ^ ^2 run function backrooms:fx/ray
execute if score #dir br.m matches 1 at @s anchored eyes positioned ^ ^ ^ rotated 90 0 positioned ^ ^ ^2 run function backrooms:fx/ray
execute if score #dir br.m matches 2 at @s anchored eyes positioned ^ ^ ^ rotated 180 0 positioned ^ ^ ^2 run function backrooms:fx/ray
execute if score #dir br.m matches 3 at @s anchored eyes positioned ^ ^ ^ rotated -90 0 positioned ^ ^ ^2 run function backrooms:fx/ray
scoreboard players add #dir br.m 1
execute if score #dir br.m matches 4.. run scoreboard players set #dir br.m 0
