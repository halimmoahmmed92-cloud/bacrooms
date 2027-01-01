execute store result score #d br.m run random value 0..3
execute if score #d br.m matches 0 if score #used0 br.m matches 1 run return run function backrooms:escape/pick_wing
execute if score #d br.m matches 1 if score #used1 br.m matches 1 run return run function backrooms:escape/pick_wing
execute if score #d br.m matches 2 if score #used2 br.m matches 1 run return run function backrooms:escape/pick_wing
execute if score #d br.m matches 3 if score #used3 br.m matches 1 run return run function backrooms:escape/pick_wing
execute if score #d br.m matches 0 run scoreboard players set #used0 br.m 1
execute if score #d br.m matches 1 run scoreboard players set #used1 br.m 1
execute if score #d br.m matches 2 run scoreboard players set #used2 br.m 1
execute if score #d br.m matches 3 run scoreboard players set #used3 br.m 1
