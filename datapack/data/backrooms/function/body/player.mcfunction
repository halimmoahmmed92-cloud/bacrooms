tag @e[type=marker,tag=br.pack,distance=..1.5,sort=nearest,limit=1] add br.open
tellraw @a[tag=br.who] ["",{"text":"You go through the pockets of ","color":"gray","italic":true},{"nbt":"ArmorItems[3].components.\"minecraft:profile\".name","entity":"@e[type=armor_stand,tag=br.corpse,sort=nearest,limit=1]"},{"text":".","color":"gray","italic":true}]
# things land in front of the body, on the side of the player
execute facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:body/spill
execute unless data entity @e[type=marker,tag=br.open,limit=1] data.items[0] run kill @e[type=marker,tag=br.open]
tag @e[type=marker,tag=br.open] remove br.open
execute unless entity @e[type=marker,tag=br.pack,distance=..1.5] run kill @s
