scoreboard players set #has br.m 1
scoreboard players add @s br.age 1
tp @s ~ ~ ~ facing entity @a[tag=br.me,limit=1] feet
execute at @s run function backrooms:stalk/eyes
execute unless entity @a[tag=br.me,distance=..36] run return run function backrooms:stalk/vanish
execute if score #lit br.cfg matches 0 if entity @a[distance=..6,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score #lit br.cfg matches 1 if entity @a[distance=..5,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score #lit br.cfg matches 2 if entity @a[distance=..4.2,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score #lit br.cfg matches 3 if entity @a[distance=..3.4,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score #lit br.cfg matches 4 if entity @a[distance=..2.6,gamemode=!spectator] run return run function backrooms:stalk/vanish
execute if score @s br.age matches 900.. run return run function backrooms:stalk/vanish
tag @s add br.target
scoreboard players set #looked br.m 0
execute as @a[distance=..40,gamemode=!spectator] if function backrooms:stalk/angle_look run scoreboard players set #looked br.m 1
tag @s remove br.target
execute if score #looked br.m matches 1 if function backrooms:stalk/sees_player run scoreboard players add @s br.seen 1
execute if score @s br.seen matches 6.. run function backrooms:stalk/vanish
