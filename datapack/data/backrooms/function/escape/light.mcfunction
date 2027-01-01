$scoreboard players set #lit$(i) br.cfg 1
scoreboard players operation #lit br.cfg = #lit0 br.cfg
scoreboard players operation #lit br.cfg += #lit1 br.cfg
scoreboard players operation #lit br.cfg += #lit2 br.cfg
scoreboard players operation #lit br.cfg += #lit3 br.cfg
$tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},{"selector":"@a[tag=br.who]"}," lit the ",{"text":"$(name)","color":"$(colour)","bold":true}," beacon. (",{"score":{"name":"#lit","objective":"br.cfg"}},"/4)"]
execute if score #lit br.cfg matches ..3 run tellraw @a[predicate=backrooms:inside] {"text":"Somewhere behind you, somebody takes one step closer.","color":"dark_gray","italic":true}
execute if score #lit br.cfg matches 4.. run function backrooms:escape/all_lit
playsound minecraft:block.beacon.activate ambient @a ~ ~ ~ 3 0.7
execute as @a[predicate=backrooms:inside] at @s run playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 0.8
execute as @a[predicate=backrooms:inside] store result score @s br.stk run random value 60..240
function backrooms:escape/sites with storage backrooms:map
