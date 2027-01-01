schedule function backrooms:second 20t replace
execute as @a if data entity @s Inventory[0] run function backrooms:light/old
scoreboard players add #pulse br.m 1
execute if score #pulse br.m matches 4.. run scoreboard players set #pulse br.m 0
execute as @e[type=marker,tag=br.site] unless score @s br.bid = #epoch br.cfg at @s run function backrooms:escape/old
execute if score #setup br.cfg matches 1 run function backrooms:escape/sites with storage backrooms:map
execute as @e[type=skeleton,tag=br.corpse,tag=!br.ok] run function backrooms:body/skeleton
