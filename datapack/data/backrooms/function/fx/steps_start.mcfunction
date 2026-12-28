execute store result score @s br.step run random value 2400..6000
execute rotated ~ 0 positioned ^ ^ ^-17 run summon marker ~ ~ ~ {Tags:["br.walk","br.new"]}
scoreboard players operation @e[type=marker,tag=br.new] br.id = @s br.id
scoreboard players set @e[type=marker,tag=br.new] br.life 120
tag @e[type=marker,tag=br.new] remove br.new
