scoreboard players add #next br.id 1
scoreboard players operation @s br.id = #next br.id
execute store result score @s br.snd run random value 100..300
execute store result score @s br.step run random value 1200..2400
