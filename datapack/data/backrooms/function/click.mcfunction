execute on target run tag @s add br.who
data remove entity @s interaction
execute if entity @s[tag=br.beacon] run function backrooms:escape/touch
execute if entity @s[tag=br.body] run function backrooms:body/search
tag @a[tag=br.who] remove br.who
