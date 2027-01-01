scoreboard players remove @s br.life 1
scoreboard players operation #p br.m = @s br.life
scoreboard players operation #p br.m %= #60 br.m
execute if score #p br.m matches 0 run playsound backrooms:phone.ring ambient @p[tag=br.me] ~ ~ ~ 2 1
execute if entity @p[tag=br.me,distance=..6] run return run function backrooms:fx/hang_up
execute if score @s br.life matches ..0 run kill @s
