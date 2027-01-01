scoreboard objectives add br.cfg dummy
scoreboard objectives add br.bat dummy
scoreboard objectives add br.click dummy
scoreboard objectives add br.stk dummy
scoreboard objectives add br.seen dummy
scoreboard objectives add br.age dummy
scoreboard objectives add br.m dummy
scoreboard objectives add br.x dummy
scoreboard objectives add br.z dummy
scoreboard objectives add br.lx dummy
scoreboard objectives add br.lz dummy
scoreboard objectives add br.ox dummy
scoreboard objectives add br.oy dummy
scoreboard objectives add br.oz dummy
scoreboard objectives add br.cd dummy
scoreboard objectives add br.leave trigger
# portals per 10x10 cell (0-100). Only set if not already chosen.
execute unless score #density br.cfg matches 0.. run scoreboard players set #density br.cfg 10
execute unless score #seed br.cfg matches 1.. store result score #seed br.cfg run random value 1..2000000000
scoreboard players set #10 br.m 10
scoreboard players set #mx br.m 73856093
scoreboard players set #mz br.m 19349663
scoreboard players set #mh br.m 1103515245
scoreboard players set #add br.m 12345
scoreboard players set #65536 br.m 65536
tellraw @a {"text":"[Backrooms v7] datapack loaded","color":"yellow"}
function backrooms:fx/setup
scoreboard players set #24 br.m 24
