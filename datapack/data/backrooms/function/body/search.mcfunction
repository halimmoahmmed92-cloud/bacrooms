playsound minecraft:item.armor.equip_leather player @a[distance=..12] ~ ~ ~ 1 0.6
execute if entity @s[tag=br.player] run return run function backrooms:body/player
# the first 8 bodies found on this server are the 8 explorers, in order; after that, some carry a torn copy
execute if score #found br.cfg matches ..8 run scoreboard players add #found br.cfg 1
scoreboard players operation #j br.m = #found br.cfg
scoreboard players set #gen br.m 0
execute if score #found br.cfg matches 9.. run function backrooms:body/copy
execute if score #j br.m matches 1 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j1 with storage backrooms:map
execute if score #j br.m matches 2 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j2 with storage backrooms:map
execute if score #j br.m matches 3 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j3 with storage backrooms:map
execute if score #j br.m matches 4 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j4 with storage backrooms:map
execute if score #j br.m matches 5 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j5 with storage backrooms:map
execute if score #j br.m matches 6 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j6 with storage backrooms:map
execute if score #j br.m matches 7 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j7 with storage backrooms:map
execute if score #j br.m matches 8 facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run function backrooms:journal/j8 with storage backrooms:map
execute if score #j br.m matches 0 run tellraw @a[tag=br.who] {"text":"You search the body. No name. No papers.","color":"gray","italic":true}
execute facing entity @a[tag=br.who,limit=1] feet rotated ~ 0 positioned ^ ^ ^0.8 run loot spawn ~ ~0.6 ~ loot backrooms:explorer
kill @s
