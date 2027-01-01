execute if block ~ ~ ~ #backrooms:opaque run return 0
execute positioned ~-0.5 ~-0.5 ~-0.5 if entity @a[tag=br.me,dx=0,dy=0,dz=0] run return 1
scoreboard players remove #steps br.m 1
execute if score #steps br.m matches ..0 run return 0
return run execute positioned ^ ^ ^0.5 run function backrooms:stalk/ray
