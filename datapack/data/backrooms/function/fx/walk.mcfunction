scoreboard players remove @s br.life 1
scoreboard players operation #p br.m = @s br.life
scoreboard players operation #p br.m %= #8 br.m
execute if score #p br.m matches 0 facing entity @p[tag=br.me] feet rotated ~ 0 run tp @s ^ ^ ^1.6
execute if score #p br.m matches 0 at @s run playsound backrooms:step.carpet ambient @p[tag=br.me] ~ ~ ~ 1.2 1
execute if score @s br.life matches ..0 run kill @s
execute if entity @p[tag=br.me,distance=..7] run kill @s
