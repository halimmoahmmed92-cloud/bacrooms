tag @s add br.me
scoreboard players operation #me br.m = @s br.id
scoreboard players set #has br.m 0
execute as @e[type=armor_stand,tag=br.stalker] if score @s br.id = #me br.m at @s run function backrooms:stalk/watch
execute if score #has br.m matches 0 run scoreboard players remove @s br.stk 1
execute if score #has br.m matches 0 if score @s br.stk matches ..0 run function backrooms:stalk/search
tag @s remove br.me
