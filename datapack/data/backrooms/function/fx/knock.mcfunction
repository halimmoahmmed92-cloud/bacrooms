execute store result score @s br.knock run random value 900..2000
scoreboard players set #knock br.m 1
function backrooms:fx/scratch
execute if score #hit br.m matches 0 run scoreboard players set @s br.knock 100
scoreboard players set #knock br.m 0
