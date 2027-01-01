# new beacon positions, all beacons off, journals start again. The next player inside decides where the centre is.
scoreboard players add #epoch br.cfg 1
scoreboard players set #setup br.cfg 0
scoreboard players set #found br.cfg 0
scoreboard players set #lit br.cfg 0
scoreboard players set #lit0 br.cfg 0
scoreboard players set #lit1 br.cfg 0
scoreboard players set #lit2 br.cfg 0
scoreboard players set #lit3 br.cfg 0
tellraw @a ["",{"text":"[Backrooms] ","color":"yellow"},"The beacons went out. The rooms have moved."]
