summon armor_stand ~ ~ ~ {Tags:["br.probe"],Invisible:1b,NoGravity:1b,Invulnerable:1b,NoBasePlate:1b,DisabledSlots:4144959}
spreadplayers ~ ~ 0 22 under 6 false @e[type=armor_stand,tag=br.probe]
execute as @e[type=armor_stand,tag=br.probe] at @s if function backrooms:stalk/good_spot run function backrooms:stalk/appear
kill @e[type=armor_stand,tag=br.probe]
scoreboard players remove #tries br.m 1
execute if score #has br.m matches 0 if score #tries br.m matches 1.. run function backrooms:stalk/try
