execute store result score #pd br.m run data get entity @s PickupDelay
execute unless score #pd br.m matches 30..40 run return 0
execute if data entity @s Thrower run return 0
execute store success score #ok br.m run data modify entity @e[type=marker,tag=br.fresh,limit=1] data.items append from entity @s Item
execute if score #ok br.m matches 1 run kill @s
