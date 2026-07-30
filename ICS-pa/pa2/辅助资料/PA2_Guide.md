# PA2 完整实现指南 — NEMU x86 指令模拟器

## Context

PA2 的目标是在 NEMU（一个简化的 x86 模拟器）中实现足够多的 i386 指令，使其能够运行一系列 C 测试程序。核心工作是：读懂已有框架 → 补全 RTL 辅助函数 → 逐条实现指令的译码和执行函数 → 填写 opcode_table → 测试。

---

## 前置准备：分支整理

在开始 PA2 前，在 `ics2017/` 目录下执行：

```bash
git commit --allow-empty -am "before starting pa2"
git checkout master
git merge pa1
git checkout -b pa2
```

---

## 目录结构速览

```
nemu/
├── include/cpu/
│   ├── reg.h       # CPU_state 结构体（寄存器定义）★需修改
│   ├── decode.h    # DecodeInfo、Operand、DHelper 声明
│   ├── exec.h      # make_EHelper 宏、EHelper 声明
│   └── rtl.h       # RTL 伪指令（内联函数）★需大量补全
├── src/cpu/
│   ├── decode/
│   │   ├── decode.c   # 所有 DHelper 实现（译码辅助函数）★需补全 SI
│   │   └── modrm.c    # ModR/M 字节解析
│   └── exec/
│       ├── exec.c        # opcode_table（指令分发表）★需填写
│       ├── all-instr.h   # 所有 make_EHelper 声明汇总 ★需添加
│       ├── arith.c       # 算术指令 ★需补全
│       ├── logic.c       # 逻辑/移位指令 ★需补全
│       ├── data-mov.c    # 数据传送指令 ★需补全
│       ├── control.c     # 控制流指令 ★需补全
│       ├── system.c      # 系统指令 ★需补全（PA2.2）
│       ├── cc.c          # 条件码 rtl_setcc ★需补全
│       ├── prefix.c      # 操作数大小前缀
│       └── special.c     # nop / inv / nemu_trap（已实现）
└── runall.sh             # 一键测试脚本
```

---

## 指令实现通用流程

每实现一条新指令，按以下步骤操作：

1. **发现未实现指令**：运行测试程序，出现 `invalid opcode(eip = 0x...)` 报错
2. **查看反汇编文件**：在 `$AM_HOME/tests/cputest/build/` 下找对应 `.txt` 反汇编，定位 eip 地址对应的指令
3. **查询 i386 手册**：确认指令功能、操作数编码（在 `阅读资料/` 目录）
4. **填写 `exec.c` 的 opcode_table**：用 `IDEX`/`IDEXW`/`EX`/`EXW` 宏填入对应位置
5. **实现译码函数**（如需新增）：在 `src/cpu/decode/decode.c` 中写 `make_DHelper`
6. **实现执行函数**：在对应的 `.c` 文件中补全 `make_EHelper` 里的 `TODO()`
7. **在 `all-instr.h` 中声明**：添加 `make_EHelper(xxx);`
8. **测试**：重新运行，直到 `HIT GOOD TRAP`

---

## PA2.1 阶段：实现基础指令

### 第一步：补全 RTL 辅助函数

**文件：`nemu/include/cpu/rtl.h`**

这些函数是所有指令实现的基础，必须先完成。

| 函数 | 语义 | 实现要点 |
|------|------|----------|
| `rtl_mv(dest, src1)` | `*dest = *src1` | 直接赋值 |
| `rtl_not(dest)` | `*dest = ~*dest` | 按位取反 |
| `rtl_sext(dest, src1, width)` | 符号扩展到32位 | 左移再算术右移：`rtl_li(&t1, 32-width*8); rtl_shl(dest,src1,&t1); rtl_sar(dest,dest,&t1)` |
| `rtl_push(src1)` | `esp-=4; M[esp]=*src1` | `cpu.esp -= 4; rtl_sm(&cpu.esp, 4, src1)` |
| `rtl_pop(dest)` | `*dest=M[esp]; esp+=4` | `rtl_lm(dest, &cpu.esp, 4); cpu.esp += 4` |
| `rtl_eq0(dest, src1)` | `*dest = (*src1==0?1:0)` | `*dest = (*src1 == 0)` |
| `rtl_eqi(dest, src1, imm)` | `*dest = (*src1==imm?1:0)` | `*dest = (*src1 == (uint32_t)imm)` |
| `rtl_neq0(dest, src1)` | `*dest = (*src1!=0?1:0)` | `*dest = (*src1 != 0)` |
| `rtl_msb(dest, src1, width)` | 取最高位 | `*dest = (*src1 >> (width*8-1)) & 1` |
| `rtl_update_ZF(result, width)` | 更新零标志 | 取低 width 字节判断是否为0，写入 `cpu.eflags.ZF` |
| `rtl_update_SF(result, width)` | 更新符号标志 | 取最高位写入 `cpu.eflags.SF` |
| `rtl_set_CF/OF/ZF/SF` | 写标志位 | `cpu.eflags.CF = *src` 等 |
| `rtl_get_CF/OF/ZF/SF` | 读标志位 | `*dest = cpu.eflags.CF` 等 |

> **注意**：使用标志位前需先在 `reg.h` 的 `CPU_state` 中添加 `eflags` 字段。

---

### 第二步：完善寄存器结构

**文件：`nemu/include/cpu/reg.h`**

当前 `CPU_state` 缺少 `eflags`。需要添加：

```c
typedef struct {
  union {
    // ... gpr 联合体（已有）
  };
  vaddr_t eip;
  // 添加 eflags
  union {
    struct {
      uint32_t CF :1;
      uint32_t    :1;  // reserved
      uint32_t PF :1;
      uint32_t    :1;
      uint32_t AF :1;
      uint32_t    :1;
      uint32_t ZF :1;
      uint32_t SF :1;
      uint32_t TF :1;
      uint32_t IF :1;
      uint32_t DF :1;
      uint32_t OF :1;
      uint32_t    :20;
    };
    uint32_t val;
  } eflags;
} CPU_state;
```

---

### 第三步：补全 decode.c 中的 SI 译码

**文件：`nemu/src/cpu/decode/decode.c`，约第36行**

`decode_op_SI` 需要读取 `op->width` 字节并做符号扩展：

```c
static inline make_DopHelper(SI) {
  op->type = OP_TYPE_IMM;
  // 读 width 字节，按有符号数解释
  int32_t raw = instr_fetch(eip, op->width);
  if (op->width == 1)      op->simm = (int8_t)raw;
  else if (op->width == 2) op->simm = (int16_t)raw;
  else                     op->simm = raw;
  rtl_li(&op->val, op->simm);
  ...
}
```

---

### 第四步：实现数据传送指令

**文件：`nemu/src/cpu/exec/data-mov.c`**

| 函数 | 功能 | 实现 |
|------|------|------|
| `push` | 压栈 | `rtl_push(&id_dest->val)` |
| `pop` | 出栈 | `rtl_pop(&t0); operand_write(id_dest, &t0)` |
| `leave` | 恢复栈帧 | `rtl_mv(&cpu.esp, &cpu.ebp); rtl_pop(&cpu.ebp)` |
| `pusha` | 压所有寄存器 | 依次 push eax/ecx/edx/ebx/esp(原值)/ebp/esi/edi |
| `popa` | 弹出所有寄存器 | 依次 pop，跳过 esp |
| `cltd` | 符号扩展 eax→edx:eax | `cpu.edx = (int32_t)cpu.eax >> 31` |
| `cwtl` | 符号扩展 ax→eax | `rtl_sext(&cpu.eax, &cpu.eax, 2)` |

`mov`、`movsx`、`movzx`、`lea` 已实现，可直接参考。

**opcode_table 中需填写（`exec.c`）：**

```c
/* 0x50~0x57 */ IDEX(r, push) × 8
/* 0x58~0x5f */ IDEX(r, pop)  × 8
/* 0x60 */      EX(pusha)
/* 0x61 */      EX(popa)
/* 0x68 */      IDEX(push_SI, push)
/* 0x6a */      IDEXW(push_SI, push, 1)
/* 0xc9 */      EX(leave)
/* 0x99 */      EX(cltd)
/* 0x98 */      EX(cwtl)
/* 0x0f 0xb6 */ IDEXW(mov_E2G, movzx, 1)   // 2字节opcode区
/* 0x0f 0xb7 */ IDEXW(mov_E2G, movzx, 2)
/* 0x0f 0xbe */ IDEXW(mov_E2G, movsx, 1)
/* 0x0f 0xbf */ IDEXW(mov_E2G, movsx, 2)
/* gp5 /0 */    IDEX(E, push)   // 0xff /6
```

---

### 第五步：实现控制流指令

**文件：`nemu/src/cpu/exec/control.c`**

| 函数 | 功能 | 实现 |
|------|------|------|
| `call` | 调用函数 | `rtl_push(&decoding.seq_eip); decoding.is_jmp = 1;` |
| `ret` | 函数返回 | `rtl_pop(&decoding.jmp_eip); decoding.is_jmp = 1;` |
| `call_rm` | 间接调用 | `rtl_push(&decoding.seq_eip); decoding.jmp_eip = id_dest->val; decoding.is_jmp = 1;` |

`jmp`、`jcc`、`jmp_rm` 已实现，可参考。

**opcode_table 中需填写：**

```c
/* 0xe8 */ IDEX(J, call)
/* 0xe9 */ IDEX(J, jmp)
/* 0xeb */ IDEXW(J, jmp, 1)
/* 0x70~0x7f */ IDEX(J, jcc) × 16
/* 0x0f 0x80~0x8f */ IDEX(J, jcc) × 16  // 2字节 jcc
/* 0xc3 */ EX(ret)
/* gp5 /2 */ IDEX(E, call_rm)
/* gp5 /4 */ IDEX(E, jmp_rm)
```

---

### 第六步：实现算术指令

**文件：`nemu/src/cpu/exec/arith.c`**

| 函数 | 功能 | 实现要点 |
|------|------|----------|
| `add` | 加法 | `rtl_add(&t2, &id_dest->val, &id_src->val); operand_write; 更新 ZF/SF/CF/OF` |
| `sub` | 减法 | `rtl_sub`，更新标志位 |
| `cmp` | 比较（不写回） | 同 sub，但不 `operand_write` |
| `inc` | 加1 | `rtl_addi(&t2, &id_dest->val, 1); operand_write; 更新 ZF/SF/OF`（不改 CF） |
| `dec` | 减1 | 同 inc，用 `rtl_subi` |
| `neg` | 取负 | `rtl_sub(&t2, &tzero, &id_dest->val); operand_write; 更新标志` |

CF 的计算：
- add：`rtl_sltu(&t0, &t2, &id_dest->val)` → CF（进位）
- sub/cmp：`rtl_sltu(&t0, &id_dest->val, &id_src->val)` → CF（借位）

OF 的计算（加法）：两个同号数相加结果异号：
```c
rtl_xor(&t0, &id_dest->val, &id_src->val); rtl_not(&t0);
rtl_xor(&t1, &id_dest->val, &t2);
rtl_and(&t0, &t0, &t1);
rtl_msb(&t0, &t0, id_dest->width);
rtl_set_OF(&t0);
```

**opcode_table 中需填写（部分）：**

```c
/* 0x00/01 */ IDEXW(G2E, add, 1), IDEX(G2E, add)
/* 0x02/03 */ IDEXW(E2G, add, 1), IDEX(E2G, add)
/* 0x04/05 */ IDEXW(I2a, add, 1), IDEX(I2a, add)
/* 0x08~0x0d */ or  (同上格式)
/* 0x20~0x25 */ and
/* 0x28~0x2d */ sub
/* 0x30~0x35 */ xor
/* 0x38~0x3d */ cmp
/* 0x40~0x47 */ IDEX(r, inc) × 8
/* 0x48~0x4f */ IDEX(r, dec) × 8
/* gp1 /0 */ add, /1 or, /2 adc, /3 sbb, /4 and, /5 sub, /6 xor, /7 cmp
/* gp3 /2 */ not, /3 neg, /4 mul, /5 imul1, /6 div, /7 idiv
/* gp4 /0 */ inc, /1 dec  (byte)
/* gp5 /0 */ inc, /1 dec  (word/dword)
/* 0x0f 0xaf */ IDEX(E2G, imul2)
/* 0x69 */ IDEX(I_E2G, imul3)
/* 0x6b */ IDEXW(SI_E2G, imul3, 1)
```

---

### 第七步：实现逻辑/移位指令

**文件：`nemu/src/cpu/exec/logic.c`**

| 函数 | 功能 | 实现 |
|------|------|------|
| `and` | 按位与 | `rtl_and(&t2,...); operand_write; 更新 ZF/SF; CF=OF=0` |
| `or` | 按位或 | 同上，用 `rtl_or` |
| `xor` | 按位异或 | 同上，用 `rtl_xor` |
| `test` | 与运算（不写回） | 同 and，不 `operand_write` |
| `not` | 按位取反 | `rtl_not(&id_dest->val); operand_write` |
| `shl` | 逻辑左移 | `rtl_shl(&t2, &id_dest->val, &id_src->val); operand_write; 更新 ZF/SF` |
| `shr` | 逻辑右移 | `rtl_shr` |
| `sar` | 算术右移 | `rtl_sar` |

**opcode_table 中需填写：**

```c
/* gp2 /4 */ shl, /5 shr, /7 sar  (0xc0/c1/d0/d1/d2/d3 均指向 gp2)
/* 0x84/85 */ IDEXW(G2E, test, 1), IDEX(G2E, test)
/* 0xa8/a9 */ IDEXW(I2a, test, 1), IDEX(I2a, test)
/* gp3 /0 */ test (需先读 Ib/Iv)
/* 0x0f 0x90~0x9f */ IDEXW(E, setcc, 1) × 16
```

---

### 第八步：实现条件码

**文件：`nemu/src/cpu/exec/cc.c`**

补全 `rtl_setcc` 中的 `switch`：

```c
case CC_O:  rtl_get_OF(dest); break;
case CC_B:  rtl_get_CF(dest); break;
case CC_E:  rtl_get_ZF(dest); break;
case CC_BE:
  rtl_get_CF(&t0); rtl_get_ZF(&t1);
  rtl_or(dest, &t0, &t1); break;
case CC_S:  rtl_get_SF(dest); break;
case CC_L:
  rtl_get_SF(&t0); rtl_get_OF(&t1);
  rtl_xor(dest, &t0, &t1); break;
case CC_LE:
  rtl_get_ZF(&t0);
  rtl_get_SF(&t1); rtl_get_OF(&t2); rtl_xor(&t1, &t1, &t2);
  rtl_or(dest, &t0, &t1); break;
```

---

## PA2.2 阶段：实现系统指令与更多指令

### 系统指令

**文件：`nemu/src/cpu/exec/system.c`**

| 函数 | 功能 | 实现要点 |
|------|------|----------|
| `lidt` | 加载中断描述符表 | 读内存，写 `cpu.idtr`（需在 CPU_state 中添加） |
| `mov_r2cr` | 写控制寄存器 | `cpu.cr[id_dest->reg] = reg_l(id_src->reg)` |
| `mov_cr2r` | 读控制寄存器 | `rtl_sr_l(id_dest->reg, &cpu.cr[id_src->reg])` |
| `int` | 软中断 | 调用 `raise_intr(id_dest->val, decoding.seq_eip)` |
| `iret` | 中断返回 | pop eip/cs/eflags |
| `in` | 端口读 | `id_dest->val = pio_read(id_src->val, id_dest->width); operand_write` |
| `out` | 端口写 | `pio_write(id_dest->val, id_src->width, id_src->val)` |

**opcode_table 中需填写：**

```c
/* 0xcd */ IDEXW(I, int, 1)
/* 0xcf */ EX(iret)
/* 0xe4/e5 */ IDEXW(in_I2a, in, 1), IDEX(in_I2a, in)
/* 0xe6/e7 */ IDEXW(out_a2I, out, 1), IDEX(out_a2I, out)
/* 0xec/ed */ IDEXW(in_dx2a, in, 1), IDEX(in_dx2a, in)
/* 0xee/ef */ IDEXW(out_a2dx, out, 1), IDEX(out_a2dx, out)
/* 0x0f 0x01 gp7 /2 */ EX(lidt)
/* 0x0f 0x20 */ IDEX(mov_cr2r, mov_cr2r)
/* 0x0f 0x22 */ IDEX(mov_r2cr, mov_r2cr)
```

---

## all-instr.h 维护

**文件：`nemu/src/cpu/exec/all-instr.h`**

每实现一个新的 `make_EHelper(xxx)`，都要在此文件添加声明：

```c
// control.c
make_EHelper(call);
make_EHelper(call_rm);
make_EHelper(ret);
make_EHelper(jcc);
make_EHelper(jmp);
make_EHelper(jmp_rm);

// data-mov.c
make_EHelper(push);
make_EHelper(pop);
make_EHelper(pusha);
make_EHelper(popa);
make_EHelper(leave);
make_EHelper(cltd);
make_EHelper(cwtl);
make_EHelper(lea);
make_EHelper(movzx);
make_EHelper(movsx);

// arith.c
make_EHelper(add);
make_EHelper(sub);
make_EHelper(cmp);
make_EHelper(inc);
make_EHelper(dec);
make_EHelper(neg);
make_EHelper(mul);
make_EHelper(imul1);
make_EHelper(imul2);
make_EHelper(imul3);
make_EHelper(div);
make_EHelper(idiv);

// logic.c
make_EHelper(and);
make_EHelper(or);
make_EHelper(xor);
make_EHelper(test);
make_EHelper(not);
make_EHelper(shl);
make_EHelper(shr);
make_EHelper(sar);
make_EHelper(setcc);

// system.c
make_EHelper(lidt);
make_EHelper(mov_r2cr);
make_EHelper(mov_cr2r);
make_EHelper(in);
make_EHelper(out);
make_EHelper(int);
make_EHelper(iret);
```

---

## 测试方法

### 单个测试

```bash
cd nemu
make ARCH=x86-nemu ALL=dummy run    # 运行 dummy 测试
make ARCH=x86-nemu ALL=add run      # 运行 add 测试
```

### 全部测试

```bash
cd nemu
bash runall.sh
```

### 测试程序列表（按难度递增）

| 测试名 | 主要涉及指令 |
|--------|-------------|
| dummy | call, ret, push, pop, mov |
| add | add, sub, cmp, jcc |
| if-else | cmp, jcc |
| sum | loop（或 cmp+jcc）|
| mov-c | mov 各种形式 |
| shift | shl, shr, sar |
| bit | and, or, xor, not |
| max / min3 | cmp, jcc |
| fact / fib / recursion | call, ret, push, pop |
| bubble-sort / quick-sort | 综合 |
| mul-longlong / add-longlong | mul, imul, adc |
| movsx | movsx, movzx |
| string | 字符串操作 |

### 调试技巧

- 出现 `invalid opcode`：查反汇编 `.txt` 文件，找对应 eip 的指令
- 出现 `HIT BAD TRAP`：说明指令实现有误，用 `-d` 开启 diff-test 与 QEMU 对比
- 在 NEMU 交互模式下用 `si N` 单步执行，`info r` 查看寄存器，`x N ADDR` 查看内存

---

## 关键宏速查

```c
// exec.c 中填写 opcode_table 用的宏
IDEXW(decode_fn, exec_fn, width)  // 指定宽度
IDEX(decode_fn, exec_fn)          // 宽度由操作数大小决定（0=默认4/2）
EXW(exec_fn, width)               // 无译码函数，指定宽度
EX(exec_fn)                       // 无译码函数

// 实现执行函数
make_EHelper(name) { ... }        // 定义在各 .c 文件
make_DHelper(name) { ... }        // 定义在 decode.c

// 操作数访问
id_src->val    // 源操作数值
id_dest->val   // 目的操作数值（读）
operand_write(id_dest, &t2)       // 写目的操作数

// 临时寄存器
t0, t1, t2, t3   // 可自由使用的临时 rtlreg_t
tzero            // 常量 0
```
