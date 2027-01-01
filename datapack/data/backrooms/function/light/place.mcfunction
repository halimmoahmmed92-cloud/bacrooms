scoreboard players set #same br.m 0
execute align xyz positioned ~0.5 ~0.5 ~0.5 as @e[type=marker,tag=br.light,distance=..0.2] if score @s br.id = #me br.m run scoreboard players set #same br.m 1
execute if score #same br.m matches 1 run return 1
execute as @e[type=marker,tag=br.light] if score @s br.id = #me br.m at @s run function backrooms:light/remove
execute unless block ~ ~ ~ minecraft:air run return fail
setblock ~ ~ ~ minecraft:light[level=15]
execute align xyz run summon marker ~0.5 ~0.5 ~0.5 {Tags:["br.light","br.newl"]}
scoreboard players operation @e[type=marker,tag=br.newl] br.id = #me br.m
tag @e[type=marker,tag=br.newl] remove br.newl
