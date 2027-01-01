tag @s add br.me
scoreboard players operation #me br.m = @s br.id
scoreboard players set #held br.m 0
execute if items entity @s weapon.mainhand *[minecraft:custom_data~{br_flashlight:1}|minecraft:custom_data~{br_flashlight:1b}] run scoreboard players set #held br.m 1
execute if items entity @s weapon.offhand *[minecraft:custom_data~{br_flashlight:1}|minecraft:custom_data~{br_flashlight:1b}] run scoreboard players set #held br.m 1
execute if score @s br.ucd matches 1.. run scoreboard players remove @s br.ucd 1
execute if score @s br.use matches 1.. run function backrooms:light/click
scoreboard players set #on br.m 0
execute if score #held br.m matches 1 if score @s br.on matches 1 run scoreboard players set #on br.m 1
execute if score #on br.m matches 1 if score @s br.bat matches ..0 run function backrooms:light/reload
execute if score #on br.m matches 1 run function backrooms:light/on
execute if score #on br.m matches 0 as @e[type=marker,tag=br.light] if score @s br.id = #me br.m at @s run function backrooms:light/remove
tag @s remove br.me
