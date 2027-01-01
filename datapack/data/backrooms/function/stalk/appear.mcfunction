data merge entity @s {ArmorItems:[{id:"minecraft:leather_boots",count:1,components:{"minecraft:dyed_color":{rgb:4868682}}},{id:"minecraft:leather_leggings",count:1,components:{"minecraft:dyed_color":{rgb:3356054}}},{id:"minecraft:leather_chestplate",count:1,components:{"minecraft:dyed_color":{rgb:33410}}},{id:"minecraft:player_head",count:1}]}
tag @s add br.stalker
tag @s remove br.probe
scoreboard players operation @s br.id = #me br.m
scoreboard players set @s br.seen 0
scoreboard players set @s br.age 0
tp @s ~ ~ ~ facing entity @a[tag=br.me,limit=1] feet
scoreboard players set #has br.m 1
summon block_display ~ ~ ~ {Tags:["br.eye","br.newe","br.eye_l"],block_state:{Name:"minecraft:white_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.07f,-0.034f,-0.01f],scale:[0.14f,0.068f,0.02f]}}
summon block_display ~ ~ ~ {Tags:["br.eye","br.newe","br.eye_r"],block_state:{Name:"minecraft:white_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.07f,-0.034f,-0.01f],scale:[0.14f,0.068f,0.02f]}}
scoreboard players operation @e[type=block_display,tag=br.newe] br.id = #me br.m
tag @e[type=block_display,tag=br.newe] remove br.newe
function backrooms:stalk/eyes
playsound backrooms:stalker.drop ambient @a[tag=br.me] ~ ~1 ~ 2 1
