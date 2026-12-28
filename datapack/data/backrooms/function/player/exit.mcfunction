scoreboard players set @s br.cd 200
effect give @s minecraft:blindness 2 0 true
execute unless score @s br.oy = @s br.oy run return run execute in minecraft:overworld run spreadplayers 0 0 0 16 false @s
execute store result storage backrooms:tmp x int 1 run scoreboard players get @s br.ox
execute store result storage backrooms:tmp y int 1 run scoreboard players get @s br.oy
execute store result storage backrooms:tmp z int 1 run scoreboard players get @s br.oz
function backrooms:player/return with storage backrooms:tmp
