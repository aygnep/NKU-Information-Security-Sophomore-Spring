# Pipeline CPU Verification Notes

## Fixed Bugs

1. `regfile.v`
   - Original problem: comments said register 0 was hardwired to zero, but the write logic still allowed `rf[0] <= wdata`.
   - Fix: ignore writes whose `waddr == 5'd0`.
   - Also changed combinational read/test ports to blocking assignment, matching combinational logic style.

2. `mem.v`
   - Original problem: combinational `always @(*)` blocks used non-blocking assignment for `dm_wen` and `dm_wdata`.
   - Fix: use blocking assignment in combinational logic. This keeps simulation scheduling consistent with intended combinational behavior.

## Original Program Check

Use the original `inst_rom.mif`.

The default `tb.v` now checks:

```text
Mem[0x1c] = 0x00000011
```

Expected Tcl Console output:

```text
PASS: original program Mem[0x1c] = 00000011
```

Recommended screenshot:

- Console with the PASS line.
- Waveform around the store checkpoint:
  - `dm_addr = 0000001c`
  - `dm_wen = f`
  - `dm_wdata = 00000011`

## Improvement Program

Files:

- `sum10_nop.asm`
- `inst_rom_sum10_nop.coe`
- `inst_rom_sum10_nop.mif`
- `tb_sum10.v`

Task:

```text
1 + 2 + ... + 10 = 55 = 0x00000037
```

Result location:

```text
Mem[0x80] = 0x00000037
$1       = 0x00000037
```

Hazard solution:

- Three `nop` instructions are inserted after every dependent `addiu`.
- This avoids RAW data hazards without adding forwarding or pipeline stall hardware.

To simulate:

1. Use `inst_rom_sum10_nop.coe` when configuring the instruction ROM IP, or copy `inst_rom_sum10_nop.mif` to the simulation directory as `inst_rom.mif`.
2. Set simulation top to `tb_sum10`.

Expected Tcl Console output:

```text
PASS: sum10 $1 = 00000037, Mem[0x80] = 00000037
```

Recommended screenshot:

- Console with the PASS line.
- Waveform near the final store:
  - `dm_addr = 00000080`
  - `dm_wen = f`
  - `dm_wdata = 00000037`
