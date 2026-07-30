# Pipeline CPU improvement task
# Computes 1+2+...+10 = 55 and stores the result to Mem[0x80].
# The CPU fetch start address is 0x34, so the ROM image begins with 13 NOPs.
# Data hazards are resolved by inserting three NOPs after each dependent ADDIU.

    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop

    addiu $1, $0, 1
    nop
    nop
    nop
    addiu $1, $1, 2
    nop
    nop
    nop
    addiu $1, $1, 3
    nop
    nop
    nop
    addiu $1, $1, 4
    nop
    nop
    nop
    addiu $1, $1, 5
    nop
    nop
    nop
    addiu $1, $1, 6
    nop
    nop
    nop
    addiu $1, $1, 7
    nop
    nop
    nop
    addiu $1, $1, 8
    nop
    nop
    nop
    addiu $1, $1, 9
    nop
    nop
    nop
    addiu $1, $1, 10
    nop
    nop
    nop
    sw    $1, 0x80($0)
done:
    j     done
    nop
