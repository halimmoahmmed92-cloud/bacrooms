execute store result score @s br.phone run random value 3600..8400
execute store result score #d br.m run random value 1..4
execute if score #d br.m matches 1 run summon marker ~22 ~1 ~6 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 2 run summon marker ~-20 ~1 ~-9 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 3 run summon marker ~7 ~1 ~-23 {Tags:["br.phone","br.newp"]}
execute if score #d br.m matches 4 run summon marker ~-8 ~1 ~21 {Tags:["br.phone","br.newp"]}
scoreboard players operation @e[type=marker,tag=br.newp] br.id = @s br.id
scoreboard players set @e[type=marker,tag=br.newp] br.life 900
tag @e[type=marker,tag=br.newp] remove br.newp
