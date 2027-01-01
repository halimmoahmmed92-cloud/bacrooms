tag @s remove br.newc
playsound minecraft:block.calcite.place player @a[distance=..12] ~ ~ ~ 0.6 1.6
execute unless data entity @s {Facing:1b} unless data entity @s {Facing:0b} run return 0
execute store result score #a br.m run data get entity @p[gamemode=!spectator] Rotation[0]
# floor: rotation 0 is north, then clockwise. Ceiling: rotation 0 is south, the other way round.
execute if data entity @s {Facing:1b} run scoreboard players add #a br.m 180
execute if data entity @s {Facing:0b} run scoreboard players operation #a br.m *= #-1 br.m
scoreboard players add #a br.m 22
scoreboard players operation #a br.m %= #360 br.m
scoreboard players operation #a br.m /= #45 br.m
execute store result entity @s ItemRotation byte 1 run scoreboard players get #a br.m
