tag @s add br.me
scoreboard players operation #me br.m = @s br.id
execute as @e[type=marker,tag=br.walk] if score @s br.id = #me br.m run tag @s add br.cur
execute rotated ~ 0 positioned ^ ^ ^20 if entity @e[type=marker,tag=br.cur,distance=..20] run kill @e[type=marker,tag=br.cur]
execute as @e[type=marker,tag=br.cur] at @s run function backrooms:fx/walk
tag @e[type=marker,tag=br.cur] remove br.cur
tag @s remove br.me
