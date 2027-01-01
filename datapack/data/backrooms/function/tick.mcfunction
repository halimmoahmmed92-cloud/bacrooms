execute as @e[type=armor_stand,tag=br.stalker] at @s run function backrooms:stalk/cleanup
execute as @e[type=marker,tag=br.light] at @s run function backrooms:light/orphan
execute as @a[gamemode=!spectator] at @s run function backrooms:player/tick
