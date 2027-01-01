scoreboard players operation @s br.seen = #lit br.cfg
kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
execute if score #lit1 br.cfg matches 0 run setblock ~8 ~1 ~8 minecraft:polished_blackstone_bricks
execute if score #lit1 br.cfg matches 1 run setblock ~8 ~1 ~8 minecraft:beacon
execute if score #lit1 br.cfg matches 1 positioned ~8 ~3 ~8 run summon block_display ~ ~ ~ {Tags:["br.glow"],block_state:{Name:"minecraft:yellow_stained_glass"},brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[-0.2f,0f,-0.2f],scale:[0.4f,2.0f,0.4f]}}
