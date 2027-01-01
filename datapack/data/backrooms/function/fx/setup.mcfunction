scoreboard objectives add br.snd dummy
scoreboard objectives add br.step dummy
scoreboard objectives add br.id dummy
scoreboard objectives add br.life dummy
scoreboard objectives add br.hum dummy
scoreboard objectives add br.dark dummy
scoreboard objectives add br.black dummy
scoreboard objectives add br.phone dummy
scoreboard objectives add br.knock dummy
scoreboard objectives add br.whisp dummy
scoreboard players set #8 br.m 8
scoreboard players set #60 br.m 60
execute unless score #dark br.cfg matches 0.. run scoreboard players set #dark br.cfg 0
