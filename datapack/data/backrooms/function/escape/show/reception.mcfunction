scoreboard players operation @s br.seen = #lit br.cfg
kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
execute if score #lit0 br.cfg matches 0 run setblock ~5 ~3 ~5 minecraft:gray_concrete
execute if score #lit0 br.cfg matches 1 run setblock ~5 ~3 ~5 minecraft:red_concrete
execute if score #lit0 br.cfg matches 1 positioned ~5 ~2.95 ~5 run summon block_display ~ ~ ~ {Tags:["br.glow"],block_state:{Name:"minecraft:red_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.51f,0f,-0.51f],scale:[1.02f,1.1f,1.02f]}}
execute if score #lit1 br.cfg matches 0 run setblock ~6 ~3 ~5 minecraft:gray_concrete
execute if score #lit1 br.cfg matches 1 run setblock ~6 ~3 ~5 minecraft:yellow_concrete
execute if score #lit1 br.cfg matches 1 positioned ~6 ~2.95 ~5 run summon block_display ~ ~ ~ {Tags:["br.glow"],block_state:{Name:"minecraft:yellow_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.51f,0f,-0.51f],scale:[1.02f,1.1f,1.02f]}}
execute if score #lit2 br.cfg matches 0 run setblock ~9 ~3 ~5 minecraft:gray_concrete
execute if score #lit2 br.cfg matches 1 run setblock ~9 ~3 ~5 minecraft:green_concrete
execute if score #lit2 br.cfg matches 1 positioned ~9 ~2.95 ~5 run summon block_display ~ ~ ~ {Tags:["br.glow"],block_state:{Name:"minecraft:green_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.51f,0f,-0.51f],scale:[1.02f,1.1f,1.02f]}}
execute if score #lit3 br.cfg matches 0 run setblock ~10 ~3 ~5 minecraft:gray_concrete
execute if score #lit3 br.cfg matches 1 run setblock ~10 ~3 ~5 minecraft:blue_concrete
execute if score #lit3 br.cfg matches 1 positioned ~10 ~2.95 ~5 run summon block_display ~ ~ ~ {Tags:["br.glow"],block_state:{Name:"minecraft:blue_concrete"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.51f,0f,-0.51f],scale:[1.02f,1.1f,1.02f]}}
execute if score #lit br.cfg matches 4.. run function backrooms:escape/open_door
