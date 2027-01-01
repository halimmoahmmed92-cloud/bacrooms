scoreboard players remove @s[scores={br.cd=1..}] br.cd 1
scoreboard players enable @s br.leave
execute if score @s br.leave matches 1.. run function backrooms:player/leave
execute if dimension minecraft:overworld if predicate backrooms:on_ground unless score @s br.cd matches 1.. run function backrooms:player/overworld
execute if dimension backrooms:level0 run function backrooms:fx/tick
execute if dimension backrooms:level0 unless score @s br.cd matches 1.. if block ~ ~-0.5 ~ minecraft:crying_obsidian run function backrooms:player/exit
execute if dimension backrooms:level0 unless score @s br.cd matches 1.. if block ~ ~-0.5 ~ minecraft:reinforced_deepslate run function backrooms:next_level/enter
