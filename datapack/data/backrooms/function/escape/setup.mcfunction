scoreboard players set #setup br.cfg 1
execute store result score #rx br.cfg run data get entity @s Pos[0]
execute store result score #rz br.cfg run data get entity @s Pos[2]
scoreboard players operation #rx br.cfg /= #16 br.m
execute store result score #off br.m run random value 4..6
execute store result score #neg br.m run random value 0..1
execute if score #neg br.m matches 1 run scoreboard players operation #off br.m *= #-1 br.m
scoreboard players operation #rx br.cfg += #off br.m
scoreboard players operation #rx br.cfg *= #16 br.m
execute store result storage backrooms:map rx int 1 run scoreboard players get #rx br.cfg
scoreboard players operation #bell br.m = #rx br.cfg
scoreboard players add #bell br.m 8
execute store result storage backrooms:map bell_x int 1 run scoreboard players get #bell br.m
scoreboard players operation #rz br.cfg /= #16 br.m
execute store result score #off br.m run random value 4..6
execute store result score #neg br.m run random value 0..1
execute if score #neg br.m matches 1 run scoreboard players operation #off br.m *= #-1 br.m
scoreboard players operation #rz br.cfg += #off br.m
scoreboard players operation #rz br.cfg *= #16 br.m
execute store result storage backrooms:map rz int 1 run scoreboard players get #rz br.cfg
scoreboard players operation #bell br.m = #rz br.cfg
scoreboard players add #bell br.m 8
execute store result storage backrooms:map bell_z int 1 run scoreboard players get #bell br.m
scoreboard players set #used0 br.m 0
scoreboard players set #used1 br.m 0
scoreboard players set #used2 br.m 0
scoreboard players set #used3 br.m 0
function backrooms:escape/place {i:0,c:"red"}
function backrooms:escape/place {i:1,c:"yellow"}
function backrooms:escape/place {i:2,c:"green"}
function backrooms:escape/place {i:3,c:"blue"}
data modify storage backrooms:map blue_x set from storage backrooms:map red_w
