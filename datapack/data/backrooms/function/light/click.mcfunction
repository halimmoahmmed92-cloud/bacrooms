scoreboard players set @s br.use 0
execute if score @s br.ucd matches 1.. run return run scoreboard players set @s br.ucd 6
scoreboard players set @s br.ucd 6
execute unless score #held br.m matches 1 run return fail
execute if score @s br.on matches 1 run return run function backrooms:light/off
scoreboard players set @s br.on 1
playsound minecraft:block.lever.click player @a[distance=..12] ~ ~ ~ 0.5 1.6
