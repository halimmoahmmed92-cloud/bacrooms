# flashlights from v7 and older become the new kind, in the same slot
execute store result score #old br.m run clear @s minecraft:flint[minecraft:custom_data~{br_flashlight:1}|minecraft:custom_data~{br_flashlight:1b}] 0
execute if score #old br.m matches 1.. run function backrooms:light/replace
