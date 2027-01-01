scoreboard players add #next br.id 1
scoreboard players operation @s br.id = #next br.id
scoreboard players set @s br.bat 2400
scoreboard players set @s br.click 200
function backrooms:kit
scoreboard players set @s br.kit 8
scoreboard players set @s br.on 0
execute store result score @s br.stk run random value 600..1200
execute store result score @s br.snd run random value 100..300
execute store result score @s br.step run random value 1200..2400
scoreboard players set @s br.hum 1
scoreboard players set @s br.black 0
execute store result score @s br.knock run random value 400..900
execute store result score @s br.whisp run random value 400..800
execute store result score @s br.phone run random value 2400..4800
