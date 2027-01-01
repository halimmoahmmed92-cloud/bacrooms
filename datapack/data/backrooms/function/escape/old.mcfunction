kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
kill @e[type=interaction,tag=br.beacon,dx=15,dy=6,dz=15]
execute if block ~8 ~1 ~8 minecraft:beacon run setblock ~8 ~1 ~8 minecraft:polished_blackstone_bricks
execute if block ~8 ~2 ~8 minecraft:bell run setblock ~8 ~2 ~8 minecraft:air
execute if block ~7 ~ ~5 minecraft:reinforced_deepslate run fill ~7 ~ ~5 ~8 ~3 ~5 minecraft:black_concrete
kill @s
