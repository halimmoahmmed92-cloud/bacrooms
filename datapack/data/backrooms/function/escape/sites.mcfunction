$execute in backrooms:level0 positioned $(rx) 1 $(rz) if loaded ~ ~ ~ run function backrooms:escape/site {room:"reception"}
$execute in backrooms:level0 positioned $(x0) 1 $(z0) if loaded ~ ~ ~ run function backrooms:escape/site {room:"red"}
$execute if score #pulse br.m matches 0 in backrooms:level0 positioned $(x0) 1 $(z0) positioned ~8 ~1 ~8 run playsound minecraft:block.beacon.ambient ambient @a[distance=..30] ~ ~ ~ 1.8 0.6
$execute in backrooms:level0 positioned $(x1) 1 $(z1) if loaded ~ ~ ~ run function backrooms:escape/site {room:"yellow"}
$execute if score #pulse br.m matches 0 in backrooms:level0 positioned $(x1) 1 $(z1) positioned ~8 ~1 ~8 run playsound minecraft:block.beacon.ambient ambient @a[distance=..30] ~ ~ ~ 1.8 0.6
$execute in backrooms:level0 positioned $(x2) 1 $(z2) if loaded ~ ~ ~ run function backrooms:escape/site {room:"green"}
$execute if score #pulse br.m matches 0 in backrooms:level0 positioned $(x2) 1 $(z2) positioned ~8 ~1 ~8 run playsound minecraft:block.beacon.ambient ambient @a[distance=..30] ~ ~ ~ 1.8 0.6
$execute in backrooms:level0 positioned $(x3) 1 $(z3) if loaded ~ ~ ~ run function backrooms:escape/site {room:"blue"}
$execute if score #pulse br.m matches 0 in backrooms:level0 positioned $(x3) 1 $(z3) positioned ~8 ~1 ~8 run playsound minecraft:block.beacon.ambient ambient @a[distance=..30] ~ ~ ~ 1.8 0.6
