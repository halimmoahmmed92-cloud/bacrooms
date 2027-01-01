execute store result score @a[tag=br.me] br.stk run random value 500..1400
execute as @e[type=block_display,tag=br.eye] if score @s br.id = #me br.m run kill @s
kill @s
