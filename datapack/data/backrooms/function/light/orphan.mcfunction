scoreboard players operation #o br.m = @s br.id
scoreboard players set #owned br.m 0
execute as @a[distance=0..,gamemode=!spectator] if score @s br.id = #o br.m run scoreboard players set #owned br.m 1
execute if score #owned br.m matches 0 run function backrooms:light/remove
