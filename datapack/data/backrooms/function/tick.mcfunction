execute as @e[type=armor_stand,tag=br.stalker] at @s run function backrooms:stalk/cleanup
execute as @e[type=marker,tag=br.light] at @s run function backrooms:light/orphan
execute as @a[gamemode=!spectator] at @s run function backrooms:player/tick
execute as @a[scores={br.dead=1..}] run function backrooms:death/check
execute as @e[type=interaction,tag=br.click] if data entity @s interaction at @s run function backrooms:click
execute as @e[type=item_frame,tag=br.newc] at @s run function backrooms:chalk/new
execute as @e[type=item_frame,tag=br.chalk] unless data entity @s Item run kill @s
