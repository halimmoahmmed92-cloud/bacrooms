execute unless score @s br.id matches 1.. run function backrooms:fx/new_player
scoreboard players remove @s br.snd 1
execute if score @s br.snd matches ..0 run function backrooms:fx/sound
scoreboard players remove @s br.step 1
execute if score @s br.step matches ..0 run function backrooms:fx/steps_start
function backrooms:fx/steps_run
execute if predicate backrooms:chance/flicker run function backrooms:fx/flicker
execute at @e[type=marker,tag=br.drip,distance=..20] if predicate backrooms:chance/drip run function backrooms:fx/drip
