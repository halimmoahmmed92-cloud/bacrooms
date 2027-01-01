execute store result score #got br.m run clear @s *[minecraft:custom_data~{br_battery:1}] 1
execute if score #got br.m matches 1.. run scoreboard players set @s br.bat 2400
execute if score #got br.m matches 1.. run playsound minecraft:block.lever.click player @s ~ ~ ~ 0.6 1.4
execute if score #got br.m matches 0 run title @s actionbar {"text":"Battery empty","color":"red"}
