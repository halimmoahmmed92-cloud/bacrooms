summon armor_stand ~ ~ ~ {Tags:["br.probe"],Invisible:1b,NoGravity:1b,Invulnerable:1b,NoBasePlate:1b,DisabledSlots:4144959}
execute if score #lit br.cfg matches 0 run spreadplayers ~ ~ 0 22 under 6 false @e[type=armor_stand,tag=br.probe]
execute if score #lit br.cfg matches 1 run spreadplayers ~ ~ 0 20 under 6 false @e[type=armor_stand,tag=br.probe]
execute if score #lit br.cfg matches 2 run spreadplayers ~ ~ 0 17 under 6 false @e[type=armor_stand,tag=br.probe]
execute if score #lit br.cfg matches 3 run spreadplayers ~ ~ 0 14 under 6 false @e[type=armor_stand,tag=br.probe]
execute if score #lit br.cfg matches 4 run spreadplayers ~ ~ 0 11 under 6 false @e[type=armor_stand,tag=br.probe]
execute as @e[type=armor_stand,tag=br.probe] at @s if function backrooms:stalk/good_spot run function backrooms:stalk/appear
kill @e[type=armor_stand,tag=br.probe]
scoreboard players remove #tries br.m 1
execute if score #has br.m matches 0 if score #tries br.m matches 1.. run function backrooms:stalk/try
