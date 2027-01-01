scoreboard players set #hit br.m 0
execute store result score #dir br.m run random value 0..3
function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
execute if score #hit br.m matches 0 run function backrooms:fx/scratch_try
