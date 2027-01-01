execute unless block ~ ~-0.5 ~ #backrooms:floor run return fail
execute unless entity @a[tag=br.me,distance=9..28] run return fail
scoreboard players set #wall br.m 0
execute if block ~1 ~1 ~ #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~-1 ~1 ~ #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~ ~1 ~1 #backrooms:walls run scoreboard players set #wall br.m 1
execute if block ~ ~1 ~-1 #backrooms:walls run scoreboard players set #wall br.m 1
execute if score #wall br.m matches 0 run return fail
execute unless function backrooms:stalk/sees_player run return fail
tag @s add br.target
execute store result score #view br.m run execute as @a[tag=br.me] run function backrooms:stalk/angle_wide
tag @s remove br.target
execute if score #view br.m matches 1 run return fail
return 1
