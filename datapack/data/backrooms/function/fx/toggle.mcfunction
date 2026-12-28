execute store success score #on br.m if block ~ ~ ~ minecraft:redstone_lamp[lit=true]
execute if score #on br.m matches 1 run setblock ~ ~ ~ minecraft:redstone_lamp[lit=false]
execute if score #on br.m matches 0 run setblock ~ ~ ~ minecraft:redstone_lamp[lit=true]
playsound backrooms:static.click block @s ~ ~ ~ 0.7 1
