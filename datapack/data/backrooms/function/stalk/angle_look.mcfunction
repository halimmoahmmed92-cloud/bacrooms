execute at @s anchored eyes facing entity @e[type=armor_stand,tag=br.target,limit=1] eyes positioned ^ ^ ^ run summon marker ^ ^ ^1 {Tags:["br.dir"]}
scoreboard players set #in br.m 0
execute at @s anchored eyes positioned ^ ^ ^ positioned ^ ^ ^1 if entity @e[type=marker,tag=br.dir,distance=..0.8] run scoreboard players set #in br.m 1
kill @e[type=marker,tag=br.dir]
return run scoreboard players get #in br.m
