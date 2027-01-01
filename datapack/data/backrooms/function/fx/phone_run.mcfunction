tag @s add br.me
scoreboard players operation #me br.m = @s br.id
execute as @e[type=marker,tag=br.phone] if score @s br.id = #me br.m at @s run function backrooms:fx/ring
tag @s remove br.me
