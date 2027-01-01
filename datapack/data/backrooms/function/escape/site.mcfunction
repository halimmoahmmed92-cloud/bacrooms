scoreboard players set #ok br.m 0
execute as @e[type=marker,tag=br.site,distance=..1.5] if score @s br.bid = #epoch br.cfg run scoreboard players set #ok br.m 1
$execute if score #ok br.m matches 0 unless entity @a[dx=15,dy=6,dz=15] run function backrooms:escape/build/$(room)
$execute as @e[type=marker,tag=br.site,distance=..1.5] unless score @s br.seen = #lit br.cfg run function backrooms:escape/show/$(room)
