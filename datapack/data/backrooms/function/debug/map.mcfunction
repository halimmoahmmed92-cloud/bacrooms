execute unless score #setup br.cfg matches 1 run return run tellraw @s "Nobody has entered the Backrooms yet."
tellraw @s ["Beacons lit: ",{"score":{"name":"#lit","objective":"br.cfg"}},"/4, explorers found: ",{"score":{"name":"#found","objective":"br.cfg"}}]
function backrooms:debug/map_lines with storage backrooms:map
