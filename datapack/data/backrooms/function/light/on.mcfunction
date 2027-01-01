scoreboard players remove @s br.bat 1
scoreboard players operation #pct br.m = @s br.bat
scoreboard players operation #pct br.m /= #24 br.m
title @s actionbar [{"text":"Battery ","color":"gray"},{"score":{"name":"#pct","objective":"br.m"},"color":"yellow"},{"text":"%","color":"yellow"}]
scoreboard players set #len br.m 32
execute at @s anchored eyes positioned ^ ^ ^ run function backrooms:light/ray
