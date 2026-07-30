# ICS2017 PA项目总结与PA2学习指南
## 第二部分：PA2 学习路线图

### PA2 的目标
PA2 = "简单复杂的机器：冯诺依曼计算机系统"
- 目标：从能执行简单指令到能运行完整的 C 程序
- 核心：实现指令的 IF-ID-EX 执行周期

### PA2 的整体架构

```
cpu-exec.c (cpu_exec)
  ↓
exec_wrapper() 在 exec.c 中
  ↓
exec_real(eip)  ← 读取一个字节的操作码
  ↓
opcode_table[opcode]  ← 查表找到对应的处理函数对
  ├── decode函数（来自 decode.c）
  │   - 解析 ModR/M 字节
  │   - 提取操作数信息
  │   - 调用 rtl_* 的 decode 版本
  │
  └── execute函数（来自 arith.c / data-mov.c / control.c）
      - 调用 RTL 基础指令
      - 更新寄存器和标志位
      - 计算结果值
```

---

## 第三部分：PA2 实现步骤

### 🔴 **第 0 步：理解 RTL (Register Transfer Language) 架构**

**学习资源**:
- 文件: `nemu/include/cpu/rtl.h`
- 文件: `nemu/include/cpu/exec.h`

**关键概念**:
RTL 是一个中间表示层，用于简化指令实现。所有 x86 指令最终都被转化为 RTL 基础操作：
- RTL 基础操作处理寄存器、内存、算术
- execute 函数通过调用 RTL 函数来实现复杂的 x86 指令

---

### 🟡 **第 1 步：实现 RTL 伪指令（优先级最高！）**

**为什么优先？** 所有其他指令实现都依赖这些函数。

**文件**: `nemu/include/cpu/rtl.h`

#### 需要实现的 RTL 伪指令（共 12 个）：

1. **EFLAGS 管理** (必须优先做，因为后续很多指令需要更新标志位):
   - `rtl_set_CF(value)` - 设置进位标志
   - `rtl_get_CF()` - 读取进位标志
   - `rtl_set_OF(value)` - 设置溢出标志
   - `rtl_get_OF()` - 读取溢出标志
   - `rtl_set_ZF(value)` - 设置零标志
   - `rtl_get_ZF()` - 读取零标志
   - `rtl_set_SF(value)` - 设置符号标志
   - `rtl_get_SF()` - 读取符号标志

2. **基本操作**:
   - `rtl_mv(dest, src)` - 寄存器间赋值
   - `rtl_not(dest)` - 按位取反
   - `rtl_sext(dest, src, width)` - 符号扩展

3. **栈操作**:
   - `rtl_push(src)` - 压栈：ESP-=4，写内存
   - `rtl_pop(dest)` - 出栈：读内存，ESP+=4

4. **辅助判断**:
   - `rtl_eq0(dest, src)` - 检查是否等于 0（用于条件跳转）
   - `rtl_eqi(dest, src, imm)` - 检查是否等于立即数
   - `rtl_neq0(dest, src)` - 检查是否不等于 0
   - `rtl_msb(dest, src, width)` - 提取最高位（用于符号）
   - `rtl_update_ZF(result, width)` - 更新零标志
   - `rtl_update_SF(result, width)` - 更新符号标志

**测试方法**:
```bash
cd /Users/peng/大二下/ICS-pa/pa1/ics2017
make clean
make CFLAGS="-O0 -g" 2>&1 | head -50
# 应该看到编译成功，可能有 assertion failures（这是预期的）
```

---

### 🟡 **第 2 步：修复指令解码**

**文件**: `nemu/src/cpu/decode/decode.c`

#### 需要修复的地方：

**函数**: `decode_op_SI()` - 符号扩展立即数解码

**当前问题**: 只是一个 `TODO()` 占位符

**需要实现**: 读取 4 字节的有符号立即数，将其存入 `op->simm`

这个函数用于解码带有符号立即数的指令（如 `add eax, -5`）。

---

### 🟡 **第 3 步：实现算术指令执行函数**

**文件**: `nemu/src/cpu/exec/arith.c`

#### 需要实现的 6 个基本函数：

| 函数 | x86指令 | 功能 | 依赖RTL |
|------|--------|------|--------|
| `exec_add` | ADD | 加法 | `rtl_add`, `rtl_update_ZFSF` |
| `exec_sub` | SUB | 减法 | `rtl_sub`, `rtl_update_ZFSF` |
| `exec_cmp` | CMP | 比较（实际是做减法但不保存结果） | `rtl_sub`, `rtl_update_ZFSF` |
| `exec_inc` | INC | 自增 | `rtl_add`, `rtl_update_ZFSF` |
| `exec_dec` | DEC | 自减 | `rtl_sub`, `rtl_update_ZFSF` |
| `exec_neg` | NEG | 取反（改变符号） | `rtl_not`, `rtl_update_ZFSF` |

**实现模式**:
参考已实现的 `exec_adc` 函数，使用 RTL 函数进行运算，然后更新标志位。

**重点**:
- 需要使用 RTL 函数进行运算
- 需要更新 EFLAGS 标志位
- `operand_write()` 用于将结果写回目的操作数

---

### 🟡 **第 4 步：实现数据移动指令执行函数**

**文件**: `nemu/src/cpu/exec/data-mov.c`

#### 需要实现的栈操作函数（3 个）：

| 函数 | x86指令 | 功能 |
|------|--------|------|
| `exec_push` | PUSH | 压栈 |
| `exec_pop` | POP | 出栈 |
| `exec_leave` | LEAVE | 恢复栈框架（相当于 `mov esp,ebp; pop ebp`） |

#### 需要实现的符号扩展函数（2 个）：

| 函数 | x86指令 | 功能 |
|------|--------|------|
| `exec_cltd` | CDQ/CWD | 把 EAX/AX 符号扩展到 EDX:EAX/DX:AX |
| `exec_cwtl` | CWDE | 把 AX 符号扩展到 EAX |

#### 需要实现的基本操作（2 个）：

| 函数 | x86指令 | 功能 |
|------|--------|------|
| `exec_pusha` | PUSHA | 压所有寄存器 |
| `exec_popa` | POPA | 弹出所有寄存器 |

**实现模式**:
PUSH/POP 必须使用你在步骤 1 实现的 `rtl_push`/`rtl_pop`。栈向下增长（ESP 减小时栈增长）。

---

### 🟡 **第 5 步：实现控制流指令执行函数**

**文件**: `nemu/src/cpu/exec/control.c`

#### 需要实现的 3 个函数：

| 函数 | x86指令 | 功能 |
|------|--------|------|
| `exec_call` | CALL | 调用函数：压栈返回地址，跳转 |
| `exec_ret` | RET | 返回函数：弹出返回地址到 EIP |
| `exec_call_rm` | CALL r/m | 间接调用：通过寄存器/内存跳转 |

**实现模式**:
- CALL：压入返回地址（下一条指令的地址），然后设置 `decoding.is_jmp = 1` 和跳转目标
- RET：弹出返回地址，设置 `decoding.is_jmp = 1` 和跳转目标

---

### 🔴 **第 6 步：填充操作码表**

**文件**: `nemu/src/cpu/exec/exec.c`

这是最繁琐的部分，需要将所有实现的指令连接到操作码表。

#### 要修复的地方：

1. **操作码表主条目** - 大约需要添加 30+ 条操作码映射
   - 0x00-0x3F: 算术、逻辑、数据移动指令
   - 0x50-0x5F: PUSH/POP 寄存器
   - 0x90: NOP
   - 0xE8: CALL
   - 0xC3: RET
   - 0xEB/0xE9: JMP
   - 0x70-0x7F: 条件跳转（JCC）
   - 0x0F 前缀：扩展指令

2. **Group 子表** - 填充 gp1-gp7
   - `gp1`: ADD/SUB/ADC/SBB 等组
   - `gp2`: 移位操作组
   - `gp3`: 乘除/NOT/NEG 组
   - `gp4`: INC/DEC 字节版本
   - `gp5`: INC/DEC/CALL/JMP/PUSH 长版本

**学习方法**:
- 查看 i386 手册（在 `阅读资料/i386.pdf`）
- 查看已有的几个操作码映射
- 填充表格（每个操作码对应一个 decode 函数和 execute 函数）

---

### 🟢 **第 7 步：测试与调试**

#### 编译：
```bash
cd /Users/peng/大二下/ICS-pa/pa1/ics2017
make clean
make
```

#### 运行简单测试：
```bash
# 运行 "dummy" 测试（最简单的 C 程序）
make run ARGS="-l /tmp/nemu.log"
```

#### 调试方式：
```bash
make gdb  # 用 GDB 调试
```

---

## 第四部分：文件导航与关键位置

### 源代码主要文件位置

```
/Users/peng/大二下/ICS-pa/pa1/ics2017/nemu/

include/
  cpu/
    exec.h         ← 执行框架头文件（EHelper 宏定义）
    rtl.h          ← RTL 伪指令定义（大量 TODO）
    reg.h          ← 寄存器定义
    decode.h       ← 解码相关定义
  monitor/
    monitor.h      ← 调试器头文件
    expr.h         ← 表达式求值头文件
    watchpoint.h   ← 监视点头文件
  common.h         ← 通用定义（调试宏）
  nemu.h           ← NEMU 全局定义

src/
  cpu/
    exec/
      exec.c       ← 🔴 主要编辑：操作码表（第 6 步）
      arith.c      ← 🟡 主要编辑：算术指令实现（第 3 步）
      data-mov.c   ← 🟡 主要编辑：移动指令实现（第 4 步）
      control.c    ← 🟡 主要编辑：控制流指令实现（第 5 步）
    decode/
      decode.c     ← 🟡 小修复：decode_op_SI 函数（第 2 步）
  monitor/
    cpu-exec.c     ← 已完成（只需了解）
    debug/
      expr.c       ← 已完成（PA1 中已做）
      watchpoint.c ← 已完成（PA1 中已做）

Makefile           ← 构建文件（不需要修改）
Makefile.git       ← Git 集成（不需要修改）
```

### 关键的包含关系

```
exec.c 中的执行器
  ↓ includes
arith.c, data-mov.c, control.c
  ↓ calls
rtl.h 中的 RTL 函数
  ↓ reads from
cpu/reg.c (寄存器实现)
memory/memory.c (内存实现)
```

---

## 第五部分：学习顺序建议

### ✅ 推荐顺序（严格按此顺序做）：

1. **理解阶段** (1-2 小时)
   - 阅读本文件
   - 快速浏览 `exec.h`, `rtl.h` 了解宏定义
   - 看一遍 `exec.c` 的操作码表结构

2. **第 1 步：实现 RTL** (3-4 小时)
   - 实现所有 RTL 伪指令
   - 编译测试（应该通过）

3. **第 2 步：修复解码** (30 分钟)
   - 修复 `decode_op_SI`

4. **第 3-5 步：实现执行器** (4-5 小时)
   - 先做 arith.c (add/sub/cmp)
   - 再做 data-mov.c (push/pop)
   - 最后做 control.c (call/ret)
   - 每个文件完成后都 make 测试

5. **第 6 步：填充操作码表** (2-3 小时)
   - 查 i386 手册对应操作码
   - 逐个添加表项
   - 分批测试（每添加 5-10 条就 make 一次）

6. **第 7 步：集成测试** (1-2 小时)
   - 运行 `dummy` 测试
   - 运行 `fact`、`fib` 等测试
   - 用 GDB 调试任何失败的案例

---

## 总结：PA1 vs PA2 的跨越

| 方面 | PA1 | PA2 |
|------|-----|-----|
| **核心任务** | 构建调试器框架 | 实现指令执行 |
| **难度** | 中等（数据结构） | 高（硬件细节） |
| **代码量** | ~500 行（已做） | ~800 行（你需要做） |
| **关键技能** | 递归、链表、正则表达式 | 位操作、CPU 架构、x86 ISA |
| **测试难度** | 简单（表达式求值） | 中等（指令正确性） |
| **时间投入** | 20-30 小时 | 30-40 小时 |

---

**相关资源**:
- PA1 实验指导：`/Users/peng/大二下/ICS-pa/pa1/pa1实验PPT.pptx`
- i386 架构手册：`/Users/peng/大二下/ICS-pa/阅读资料/i386.pdf`
- 完整课程资料：`/Users/peng/大二下/ICS-pa/ics2017_html/`
