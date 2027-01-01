execute store result score #got br.m run clear @s *[minecraft:custom_data~{br_battery:1}|minecraft:custom_data~{br_battery:1b}] 1
execute if score #got br.m matches 1.. run scoreboard players set @s br.bat 2400
execute if score #got br.m matches 1.. run return run playsound minecraft:block.lever.click player @s ~ ~ ~ 0.6 1.4
scoreboard players set @s br.on 0
scoreboard players set #on br.m 0
title @s actionbar {"text":"Battery empty","color":"red"}
playsound minecraft:block.lever.click player @s ~ ~ ~ 0.5 0.8
