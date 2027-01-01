scoreboard players set @s br.kit 8
give @s minecraft:item_frame[minecraft:custom_data={br_chalk:1},minecraft:item_model="backrooms:chalk",minecraft:item_name="\"Chalk\"",minecraft:entity_data={id:"minecraft:item_frame",Invisible:1b,ItemDropChance:0.0f,Tags:["br.chalk","br.newc"],Item:{id:"minecraft:flint",count:1,components:{"minecraft:item_model":"backrooms:chalk_arrow"}}}] 16
tellraw @s {"text":"There is a piece of chalk in your pocket. Use it on a floor or a wall to leave an arrow.","color":"gray","italic":true}
