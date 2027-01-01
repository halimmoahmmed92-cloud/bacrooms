execute store result score @s br.snd run random value 160..600
execute store result score #r br.m run random value 4..4
execute store result score #d br.m run random value 1..4
execute if score #d br.m matches 1 positioned ~9 ~2 ~3 run function backrooms:fx/pick
execute if score #d br.m matches 2 positioned ~-8 ~2 ~-5 run function backrooms:fx/pick
execute if score #d br.m matches 3 positioned ~4 ~1 ~-10 run function backrooms:fx/pick
execute if score #d br.m matches 4 positioned ~-3 ~1 ~9 run function backrooms:fx/pick
