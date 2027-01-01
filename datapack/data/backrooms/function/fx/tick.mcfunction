execute unless score @s br.id matches 1.. run function backrooms:fx/new_player
scoreboard players remove @s br.snd 1
execute if score @s br.snd matches ..0 run function backrooms:fx/sound
scoreboard players remove @s br.step 1
execute if score @s br.step matches ..0 run function backrooms:fx/steps_start
function backrooms:fx/steps_run
scoreboard players remove @s br.hum 1
execute if score @s br.hum matches ..0 unless score @s br.black matches 1.. run function backrooms:fx/hum
scoreboard players remove @s br.black 1
execute if score @s br.black matches ..-3600 if predicate backrooms:chance/blackout run function backrooms:fx/blackout
scoreboard players remove @s br.phone 1
execute if score @s br.phone matches ..0 run function backrooms:fx/phone_start
function backrooms:fx/phone_run
scoreboard players remove @s br.knock 1
execute if score @s br.knock matches ..0 run function backrooms:fx/knock
scoreboard players remove @s br.whisp 1
execute if score #dark br.cfg matches 1 run effect give @s minecraft:darkness 3 0 true
execute if predicate backrooms:chance/flicker run function backrooms:fx/flicker
execute at @e[type=marker,tag=br.drip,distance=..20] if predicate backrooms:chance/drip run function backrooms:fx/drip
function backrooms:stalk/player
function backrooms:light/player
scoreboard players remove @s br.click 1
execute if score @s br.click matches ..0 run function backrooms:fx/softclick
execute unless score @s br.kit matches 8.. run function backrooms:upgrade
execute unless score #setup br.cfg matches 1 run function backrooms:escape/setup
