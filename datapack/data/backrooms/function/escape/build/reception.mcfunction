kill @e[type=marker,tag=br.site,distance=..1.5]
kill @e[type=painting,dx=15,dy=6,dz=15]
kill @e[type=block_display,tag=br.glow,dx=15,dy=6,dz=15]
kill @e[type=interaction,tag=br.beacon,dx=15,dy=6,dz=15]
place template backrooms:reception ~ ~ ~
summon marker ~ ~ ~ {Tags:["br.site","br.news"]}
scoreboard players operation @e[tag=br.news,distance=..24] br.bid = #epoch br.cfg
scoreboard players set @e[type=marker,tag=br.news,distance=..1.5] br.seen -1
tag @e[tag=br.news,distance=..24] remove br.news
