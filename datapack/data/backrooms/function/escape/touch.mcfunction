execute unless score @s br.bid = #epoch br.cfg run return run kill @s
scoreboard players set #already br.m 0
execute if entity @s[tag=br.c0] if score #lit0 br.cfg matches 1 run scoreboard players set #already br.m 1
execute if entity @s[tag=br.c1] if score #lit1 br.cfg matches 1 run scoreboard players set #already br.m 1
execute if entity @s[tag=br.c2] if score #lit2 br.cfg matches 1 run scoreboard players set #already br.m 1
execute if entity @s[tag=br.c3] if score #lit3 br.cfg matches 1 run scoreboard players set #already br.m 1
execute if score #already br.m matches 1 run return run tellraw @a[tag=br.who] {"text":"It is already burning. The glass is warm.","color":"gray","italic":true}
execute store result score #got br.m run clear @a[tag=br.who,limit=1] *[minecraft:custom_data~{br_battery:1}|minecraft:custom_data~{br_battery:1b}] 1
execute if score #got br.m matches 0 run playsound minecraft:block.dispenser.fail block @a[distance=..12] ~ ~ ~ 0.8 0.6
execute if score #got br.m matches 0 run return run tellraw @a[tag=br.who] {"text":"No power. There is a slot in the base, about the size of a battery.","color":"gray","italic":true}
execute if entity @s[tag=br.c0] run function backrooms:escape/light {i:0,name:"RED",colour:"red"}
execute if entity @s[tag=br.c1] run function backrooms:escape/light {i:1,name:"YELLOW",colour:"yellow"}
execute if entity @s[tag=br.c2] run function backrooms:escape/light {i:2,name:"GREEN",colour:"green"}
execute if entity @s[tag=br.c3] run function backrooms:escape/light {i:3,name:"BLUE",colour:"blue"}
