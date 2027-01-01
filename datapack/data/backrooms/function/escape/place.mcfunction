function backrooms:escape/pick_wing
execute store result score #f br.m run random value 5..8
execute store result score #s br.m run random value 2..4
execute store result score #t br.m run random value 0..1
scoreboard players operation #f br.m *= #16 br.m
scoreboard players operation #s br.m *= #16 br.m
$execute store result storage backrooms:map $(c)_f int 1 run scoreboard players get #f br.m
$execute store result storage backrooms:map $(c)_s int 1 run scoreboard players get #s br.m
$execute if score #d br.m matches 0 run data modify storage backrooms:map $(c)_w set value "north"
$execute if score #d br.m matches 1 run data modify storage backrooms:map $(c)_w set value "east"
$execute if score #d br.m matches 2 run data modify storage backrooms:map $(c)_w set value "south"
$execute if score #d br.m matches 3 run data modify storage backrooms:map $(c)_w set value "west"
execute store result score #ns br.m if score #d br.m matches 0
execute if score #d br.m matches 2 run scoreboard players set #ns br.m 1
$execute if score #ns br.m matches 1 if score #t br.m matches 0 run data modify storage backrooms:map $(c)_t set value "west"
$execute if score #ns br.m matches 1 if score #t br.m matches 1 run data modify storage backrooms:map $(c)_t set value "east"
$execute if score #ns br.m matches 0 if score #t br.m matches 0 run data modify storage backrooms:map $(c)_t set value "north"
$execute if score #ns br.m matches 0 if score #t br.m matches 1 run data modify storage backrooms:map $(c)_t set value "south"
# north and west are the negative directions
execute if score #d br.m matches 0 run scoreboard players operation #f br.m *= #-1 br.m
execute if score #d br.m matches 3 run scoreboard players operation #f br.m *= #-1 br.m
execute if score #t br.m matches 0 run scoreboard players operation #s br.m *= #-1 br.m
scoreboard players operation #px br.m = #rx br.cfg
scoreboard players operation #pz br.m = #rz br.cfg
execute if score #ns br.m matches 1 run scoreboard players operation #pz br.m += #f br.m
execute if score #ns br.m matches 1 run scoreboard players operation #px br.m += #s br.m
execute if score #ns br.m matches 0 run scoreboard players operation #px br.m += #f br.m
execute if score #ns br.m matches 0 run scoreboard players operation #pz br.m += #s br.m
$execute store result storage backrooms:map x$(i) int 1 run scoreboard players get #px br.m
$execute store result storage backrooms:map z$(i) int 1 run scoreboard players get #pz br.m
