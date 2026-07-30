# Lab6 单周期 CPU 改进实验

## 工程说明

在原有 16 条 MIPS 指令的单周期 CPU 基础上，新增 3 条不同类型的指令（`sra`、`ori`、`addi`），扩展至 19 条指令。所有新增指令均复用 ALU 已有运算，ALU 模块无需修改。

## 文件结构

```
Lab6_Single_Cycle_CPU_Improved/
├── src/                            # Verilog 源文件
│   ├── single_cycle_cpu.v          # CPU 顶层模块（19 条指令）
│   ├── alu.v                       # ALU 模块（12 种运算，未修改）
│   ├── regfile.v                   # 32 个 32 位寄存器堆
│   ├── inst_rom.v                  # 指令存储器（23 条指令）
│   ├── data_ram.v                  # 数据存储器
│   ├── adder.v                     # 32 位加法器子模块
│   ├── single_cycle_cpu_display.v  # FPGA 顶层显示模块
│   ├── single_cycle_cpu.xdc        # Vivado 引脚约束
│   └── tb_new.v                    # 新增指令仿真验证
├── report/
│   ├── lab6.tex                    # 实验报告（LaTeX）
│   ├── yibin.sty                   # LaTeX 样式文件
│   └── figures/
│       └── NKU.png                 # 南开 logo
└── README.md
```

## 原有 16 条指令

| 类型 | 指令 | 操作码/funct | ALU 控制位 | 功能说明 |
|------|------|-------------|-----------|---------|
| R | `addu` | op=000000, funct=100001 | alu_control[11] | 无符号加法 |
| R | `subu` | op=000000, funct=100011 | alu_control[10] | 无符号减法 |
| R | `slt` | op=000000, funct=101010 | alu_control[9] | 小于置位 |
| R | `and` | op=000000, funct=100100 | alu_control[7] | 按位与 |
| R | `nor` | op=000000, funct=100111 | alu_control[6] | 按位或非 |
| R | `or` | op=000000, funct=100101 | alu_control[5] | 按位或 |
| R | `xor` | op=000000, funct=100110 | alu_control[4] | 按位异或 |
| R | `sll` | op=000000, funct=000000 | alu_control[3] | 逻辑左移 |
| R | `srl` | op=000000, funct=000010 | alu_control[2] | 逻辑右移 |
| I | `addiu` | op=001001 | alu_control[11] | 立即数加法 |
| I | `beq` | op=000100 | — | 相等分支 |
| I | `bne` | op=000101 | — | 不等分支 |
| I | `lw` | op=100011 | alu_control[11] | 加载字 |
| I | `sw` | op=101011 | alu_control[11] | 存储字 |
| I | `lui` | op=001111 | alu_control[0] | 高位加载 |
| J | `j` | op=000010 | — | 直接跳转 |

## 新增 3 条指令

| 类型 | 指令 | 操作码/funct | ALU 控制位 | 写入寄存器 | 功能说明 |
|------|------|-------------|-----------|-----------|---------|
| R | `sra` | op=000000, funct=000011 | alu_control[1] | rd | 算术右移 |
| I | `ori` | op=001101 | alu_control[5] | rt | 或立即数（零扩展） |
| I | `addi` | op=001000 | alu_control[11] | rt | 加立即数（符号扩展） |

### 1. sra --- 算术右移（R 型）

- **操作码**：op=000000, funct=6'b000011
- **格式**：`sra rd, rt, sa`
- **功能**：将 rt 寄存器的值算术右移 sa 位，高位补符号位，结果写入 rd
- **ALU 复用**：算术右移（alu_control[1]），ALU 中已有三级 mux 级联移位器
- **译码条件**：`op_zero & (rs==5'd0) & (funct == 6'b000011)`

### 2. ori --- 或立即数（I 型）

- **操作码**：op=6'b001101
- **格式**：`ori rt, rs, imm`
- **功能**：rs 寄存器值与零扩展的 16 位立即数按位或，结果写入 rt
- **ALU 复用**：按位或（alu_control[5]）
- **关键**：使用零扩展 `{16'd0, imm}` 而非符号扩展

### 3. addi --- 加立即数（I 型）

- **操作码**：op=6'b001000
- **格式**：`addi rt, rs, imm`
- **功能**：rs 寄存器值与符号扩展的 16 位立即数相加，结果写入 rt
- **ALU 复用**：加法（alu_control[11]）
- **说明**：本实现不检测溢出，功能与 addiu 相同

## 修改文件清单

| 文件 | 是否修改 | 说明 |
|------|---------|------|
| `single_cycle_cpu.v` | 是 | 新增指令译码、ALU 控制、操作数选择、写回逻辑 |
| `inst_rom.v` | 是 | 扩展至 23 条指令，新增测试指令，修改跳转目标 |
| `alu.v` | 否 | 已有 sra 实现，无需修改 |
| `regfile.v` | 否 | 无需修改 |
| `data_ram.v` | 否 | 无需修改 |
| `adder.v` | 否 | 无需修改 |
| `single_cycle_cpu_display.v` | 否 | 无需修改 |

## 综合与验证步骤

1. 在 Vivado 中创建工程，添加 `src/` 目录下所有文件
2. 综合（Synthesis）→ 实现（Implementation）→ 生成 Bitstream
3. 下载至实验箱
4. 逐条按动按钮执行指令，观察 LCD 显示的寄存器值

## 测试用例

测试指令的操作数基于前 20 条指令执行后 `$6 = 0xFFFFFFE2`（由 `nor $6, $5, $2` 计算得到）。

| 指令 | 编码 | 源操作数 | 立即数/移位量 | 期望结果 | 写入寄存器 |
|------|------|---------|-------------|---------|-----------|
| `sra $13,$6,3` | 0x000668C3 | $6=0xFFFFFFE2 | sa=3 | 0xFFFFFFFC | $13 (rd) |
| `ori $14,$6,15` | 0x34CE000F | $6=0xFFFFFFE2 | imm=15 | 0xFFFFFFEF | $14 (rt) |
| `addi $15,$6,1` | 0x20CF0001 | $6=0xFFFFFFE2 | imm=1 | 0xFFFFFFE3 | $15 (rt) |

## 注意事项

1. `inst_rom[19]` 的跳转目标已从 `0x00` 改为 `0x50`（字节地址，对应指令地址 20），否则新增指令不会被执行
2. `ori` 使用零扩展，`addi` 使用符号扩展，两者通过 `inst_imm_sign` 和 `inst_ORI` 信号区分
3. `sra` 的移位量来自指令的 sa 域（inst[10:6]），通过 `inst_shf_sa` 信号选择 ALU 操作数 1
