scoreboard players set #gen br.m 3
execute store result score #j br.m run random value 1..16
execute if score #j br.m matches 9.. run scoreboard players set #j br.m 0
