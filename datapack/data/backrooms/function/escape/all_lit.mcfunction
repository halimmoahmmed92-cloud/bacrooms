tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},{"text":"All four beacons are burning. In the Reception, behind the desk, a door is open.","color":"gold"}]
execute as @a[predicate=backrooms:inside] at @s run playsound minecraft:block.end_portal.spawn ambient @s ~ ~ ~ 0.6 0.5
