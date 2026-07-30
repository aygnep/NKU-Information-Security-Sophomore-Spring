# Lab4 ALU 模块改进实验

## 工程说明

本工程基于龙芯实验平台的 ALU 模块，在原有 12 种运算的基础上新增 3 种运算，使 ALU 总共支持 15 种运算。控制信号采用 15 位 one-hot 编码方式。

## 文件结构

```
Lab4_ALU_Improved/
├── src/
│   ├── alu.v          # ALU 核心模块（15 种运算）
│   ├── adder.v        # 32 位加法器子模块
│   ├── alu_display.v  # FPGA 顶层显示/驱动模块
│   └── alu.xdc        # Vivado 引脚约束文件
├── report/
│   ├── lab4_alu_report.tex  # LaTeX 实验报告
│   └── figures/             # 上箱验证照片目录
└── README.md
```

## 原始 ALU 支持的 12 种运算

| 控制位 | 运算名称 | 功能说明 |
|--------|----------|----------|
| `alu_control[11]` | `alu_add`  | 加法运算：src1 + src2 |
| `alu_control[10]` | `alu_sub`  | 减法运算：src1 - src2 |
| `alu_control[9]`  | `alu_slt`  | 有符号数比较，小则置位（src1 < src2 ? 1 : 0） |
| `alu_control[8]`  | `alu_sltu` | 无符号数比较，小则置位（src1 < src2 ? 1 : 0） |
| `alu_control[7]`  | `alu_and`  | 按位与：src1 & src2 |
| `alu_control[6]`  | `alu_nor`  | 按位或非：~(src1 \| src2) |
| `alu_control[5]`  | `alu_or`   | 按位或：src1 \| src2 |
| `alu_control[4]`  | `alu_xor`  | 按位异或：src1 ^ src2 |
| `alu_control[3]`  | `alu_sll`  | 逻辑左移：src2 << src1[4:0] |
| `alu_control[2]`  | `alu_srl`  | 逻辑右移：src2 >> src1[4:0] |
| `alu_control[1]`  | `alu_sra`  | 算术右移：src2 算术右移 src1[4:0] 位 |
| `alu_control[0]`  | `alu_lui`  | 高位加载：{src2[15:0], 16'd0} |

## 本次新增的 3 种运算

| 控制位 | 运算名称 | 类型 | 功能说明 |
|--------|----------|------|----------|
| `alu_control[12]` | `alu_lbu`  | 数据加载运算 | 字节无符号加载：取 src2 低 8 位，零扩展至 32 位 |
| `alu_control[13]` | `alu_nand` | 位运算 | 按位与非：~(src1 & src2) |
| `alu_control[14]` | `alu_seq`  | 比较运算 | 等于比较：src1 == src2 ? 1 : 0 |

### 新增运算详细说明

#### 1. lbu（Load Byte Unsigned）— 数据加载运算

- **操作码**：`alu_control[12] = 1'b1`
- **输入**：`alu_src2` 为被加载数据
- **输出**：`{24'd0, alu_src2[7:0]}`
- **功能**：提取 `alu_src2` 的低 8 位，高位补零扩展为 32 位。对应 MIPS 指令中的 `lbu`（Load Byte Unsigned），常用于从内存加载无符号字节数据。

#### 2. nand（Bitwise NAND）— 位运算

- **操作码**：`alu_control[13] = 1'b1`
- **输入**：`alu_src1`、`alu_src2` 为两个操作数
- **输出**：`~(alu_src1 & alu_src2)`
- **功能**：对两个操作数执行按位与运算后，再按位取反。`nand` 是通用逻辑门，任何布尔函数均可仅由 `nand` 门实现，在数字电路设计中具有理论基础意义。

#### 3. seq（Set Equal）— 比较运算

- **操作码**：`alu_control[14] = 1'b1`
- **输入**：`alu_src1`、`alu_src2` 为两个操作数
- **输出**：`(alu_src1 == alu_src2) ? 32'd1 : 32'd0`
- **功能**：比较两个 32 位操作数是否相等，相等则结果为 1，否则为 0。该运算可作为分支判断（`beq`）的数据通路基础。

## 综合与验证步骤

### 1. 创建 Vivado 工程

1. 打开 Vivado，选择 **Create New Project**。
2. 工程类型选择 **RTL Project**。
3. 添加源文件：`src/alu.v`、`src/adder.v`、`src/alu_display.v`。
4. 添加约束文件：`src/alu.xdc`。
5. 目标器件选择实验箱对应的 FPGA 型号（如 xc7a200t）。

### 2. 综合与实现

```
Flow Navigator → Run Synthesis → Run Implementation → Generate Bitstream
```

### 3. 下载至实验箱

1. 连接实验箱电源和 JTAG 下载线。
2. 在 Vivado 中打开 **Hardware Manager**。
3. 点击 **Open Target → Auto Connect**。
4. 点击 **Program Device**，选择生成的 `.bit` 文件。
5. 下载完成后，LCD 触摸屏应显示 ALU 操作界面。

### 4. 上箱验证操作流程

| 步骤 | 操作 | 说明 |
|------|------|------|
| 1 | 拨动 `input_sel = 2'b00` | 选择输入控制信号模式 |
| 2 | 触摸屏输入 `alu_control` | 15 位 one-hot 编码，每次仅置一位 |
| 3 | 拨动 `input_sel = 2'b10` | 选择输入 `alu_src1` |
| 4 | 触摸屏输入 `alu_src1` | 操作数 1（移位量或比较数） |
| 5 | 拨动 `input_sel = 2'b11` | 选择输入 `alu_src2` |
| 6 | 触摸屏输入 `alu_src2` | 操作数 2（被移位或被比较数） |
| 7 | 观察 LCD 显示 | 查看 `RESUL`（ALU 结果）及新增运算的独立显示项 |

LCD 触摸屏显示条目说明：

| 条目 | 名称 | 内容 |
|------|------|------|
| 1 | SRC_1 | alu_src1 |
| 2 | SRC_2 | alu_src2 |
| 3 | CONTR | alu_control（15 位） |
| 4 | RESUL | ALU 当前选中运算的结果 |
| 5 | LBU_R | lbu 运算结果（字节无符号加载） |
| 6 | NANDR | nand 运算结果（按位与非） |
| 7 | SEQ_R | seq 运算结果（等于比较） |

## 新增运算测试用例

| 运算 | alu_src1 | alu_src2 | alu_control | 期望输出 | 说明 |
|------|----------|----------|-------------|----------|------|
| lbu  | - | `0x1234_5678` | `15'b1_0000_0000_0000` | `0x0000_0078` | 取低 8 位零扩展 |
| nand | `0xFFFF_0000` | `0x00FF_00FF` | `15'b0_1000_0000_0000` | `0xFF00_FF00` | 按位与非 |
| seq  | `0x0000_1234` | `0x0000_1234` | `15'b0_0100_0000_0000` | `0x0000_0001` | 相等比较 |
| seq  | `0x0000_1234` | `0x0000_5678` | `15'b0_0100_0000_0000` | `0x0000_0000` | 不相等比较 |

## 注意事项

- `alu_control` 为 **one-hot 编码**，同一时刻只能有一位为 1，否则结果不确定。
- 移位运算中 `alu_src1[4:0]` 为移位量，最大支持 31 位移位。
- `lbu` 运算忽略 `alu_src1`，仅使用 `alu_src2` 的低 8 位。
- `seq` 运算输出为 32 位，仅最低位有效（0 或 1），高位均为 0。
