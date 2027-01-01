execute if score #lit br.cfg matches 0 store result score @a[tag=br.me] br.stk run random value 500..1400
execute if score #lit br.cfg matches 1 store result score @a[tag=br.me] br.stk run random value 380..1050
execute if score #lit br.cfg matches 2 store result score @a[tag=br.me] br.stk run random value 280..780
execute if score #lit br.cfg matches 3 store result score @a[tag=br.me] br.stk run random value 200..560
execute if score #lit br.cfg matches 4 store result score @a[tag=br.me] br.stk run random value 120..380
execute as @e[type=block_display,tag=br.eye] if score @s br.id = #me br.m run kill @s
kill @s
