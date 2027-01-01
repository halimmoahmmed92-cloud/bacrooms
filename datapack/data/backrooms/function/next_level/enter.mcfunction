# =====================================================================
# PLACEHOLDER: the next level goes here.
# Runs as and at a player who steps through the door behind the Reception
# desk, once all four beacons are lit.
# When the next dimension exists (data/backrooms/dimension/level1.json),
# replace everything below with something like:
#   scoreboard players set @s br.cd 100
#   execute in backrooms:level1 run tp @s 0 2 0
# =====================================================================
scoreboard players set @s br.cd 60
effect give @s minecraft:blindness 2 0 true
title @s times 10 50 20
title @s subtitle {"text":"This level is not built yet.","color":"gray"}
title @s title {"text":"LEVEL 1","color":"yellow"}
playsound backrooms:deep.drone ambient @s ~ ~ ~ 1.5 0.6
tp @s ~ ~ ~3
