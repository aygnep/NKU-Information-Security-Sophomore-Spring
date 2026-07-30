# PA3 详解与实现手册

本文面向当前仓库 `/Users/peng/大二下/ICS-pa/pa3/ics2017-pa3`，依据
`/Users/peng/大二下/ICS-pa/pa3/官方ppt、pdf/NK实验PA3流程.pdf` 的流程整理。

目标不是给一份机械的答案，而是把 PA3 中每个概念为什么成立、代码为什么这样写、
变量从哪里来、模块之间如何协作讲清楚。你可以把它当作边读边实现 PA3 的主线手册。

## 0. PA3 到底在做什么

PA2 已经让 NEMU 能执行普通程序，也让 AM 上的程序能使用简单的 TRM/IOE 接口。
PA3 的主题是“异常控制流”和“操作系统作为运行时环境”。更具体地说，PA3 让你搭起：

1. NEMU 的异常/中断硬件机制：`lidt`、`int`、`iret`、`raise_intr()`。
2. AM 的 ASYE 抽象：把硬件异常包装成 `_Event` 和 `_RegSet`。
3. Nanos-lite 的系统调用分发：用户程序通过 `int $0x80` 请求内核服务。
4. Navy-apps 的用户态运行时：`libc` 和 `libos` 把 `printf/fread/fwrite` 变成系统调用。
5. Nanos-lite 的文件系统和设备文件：把 ramdisk、VGA、键盘、时钟包装成文件。
6. 最终让 PAL 这样的复杂用户程序能通过文件和设备抽象运行起来。

这条链路的层次关系是：

```text
PAL / tests/hello / tests/bmp
  -> Navy-apps libc: printf, fread, fwrite, malloc, fopen
  -> Navy-apps libos: _open, _read, _write, _lseek, _sbrk
  -> int $0x80
  -> NEMU: raise_intr, IDT, trap entry
  -> AM ASYE: trap.S, _RegSet, irq_handle
  -> Nanos-lite: do_event, do_syscall, fs_*, device_*
  -> AM IOE/TRM: _putc, _draw_rect, _read_key, _uptime
  -> NEMU devices: serial, vga, keyboard, timer
```

理解 PA3 的关键是：用户程序不能直接依赖 AM，因为它运行在操作系统之上；用户程序要通过系统调用使用操作系统服务；
操作系统再通过 AM 使用硬件抽象；AM 的 x86-nemu 实现最终落到 NEMU 模拟出来的设备和 CPU 行为上。

## 1. 项目目录和当前代码状态

当前仓库由四个主要子项目组成：

- `nemu/`：模拟器。PA3 需要补异常指令、IDTR、`raise_intr()`，以及后续设备支持。
- `nexus-am/`：Abstract Machine。PA3 重点在 `am/arch/x86-nemu` 的 ASYE/IOE/PTE。
- `nanos-lite/`：简化操作系统。PA3 的 loader、系统调用、文件系统、设备文件在这里实现。
- `navy-apps/`：用户程序和用户态库。PA3 中的 `dummy/hello/text/bmp/events/pal` 都来自这里。

你当前代码里，PA3 关键骨架大致是：

- `nanos-lite/src/loader.c` 已经有 raw loader：把整个 ramdisk 搬到 `0x4000000`。
- `nanos-lite/src/main.c` 中 `HAS_ASYE` 还被注释，打开后才会初始化异常处理。
- `nanos-lite/src/syscall.c` 只取了 `SYSCALL_ARG1(r)`，还没有分发任何系统调用。
- `nanos-lite/src/fs.c` 只有文件表和 `init_fs()` 骨架。
- `nanos-lite/src/device.c` 的 `/dev/events`、`/proc/dispinfo`、`/dev/fb` 都还未实现。
- `navy-apps/libs/libos/src/nanos.c` 中多数 `_open/_read/_write/_lseek` 只是调用 `_exit()`。
- `nemu/src/cpu/exec/system.c` 中 `lidt/int/iret` 是 `TODO()`。
- `nemu/src/cpu/intr.c` 中 `raise_intr()` 是 `TODO()`。
- `nexus-am/am/arch/x86-nemu/include/arch.h` 中 `_RegSet` 顺序和 `SYSCALL_ARGx` 宏还需要按 trap frame 修正。

如果你想按“文件清单”直接推进实现，先读完第 15 章。前面的章节负责解释为什么，第 15 章负责告诉你每一步在哪些文件补什么。

## 2. 阶段一：raw loader 运行第一个用户程序

### 2.1 为什么需要 loader

程序在磁盘或 ramdisk 上只是字节序列。CPU 不能直接“执行文件”，它只能从内存地址取指令。
所以 loader 的基本任务是：

1. 找到可执行内容在哪里。
2. 知道应该搬多少字节。
3. 把这些字节放到约定的内存位置。
4. 返回入口地址，让内核跳过去执行。

在真实 OS 中，loader 要解析 ELF 的 program header，把不同段加载到不同虚拟地址，还要处理 `.bss`、权限和动态链接。
但 PA3 起步阶段为了聚焦异常和系统调用，`nanos-lite/Makefile` 用 `objcopy -O binary` 把用户程序转成 raw binary。
因此 ramdisk 里的内容已经是“可直接搬到运行地址的程序镜像”。

### 2.2 变量从哪里来

`nanos-lite/src/loader.c` 里：

```c
#define DEFAULT_ENTRY ((void *)0x4000000)
extern void ramdisk_read(void *buf, off_t offset, size_t len);
extern size_t get_ramdisk_size();
```

- `DEFAULT_ENTRY` 来自 PA3 约定：Navy-apps 当前把用户程序链接到 `0x4000000`。
- `ramdisk_read()` 来自 `nanos-lite/src/ramdisk.c`，它从内核内嵌的 ramdisk 字节数组中复制数据。
- `get_ramdisk_size()` 返回当前 ramdisk 总长度。
- `ramdisk_start/ramdisk_end` 来自 `nanos-lite/src/initrd.S` 里的 `.incbin "build/ramdisk.img"`。

所以 raw loader 的逻辑成立，是因为 Makefile 已经提前保证：

```text
用户 ELF -> objcopy -> raw binary -> ramdisk.img -> initrd.S -> Nanos-lite 内存
```

loader 只需要：

```c
ramdisk_read(DEFAULT_ENTRY, 0, get_ramdisk_size());
return DEFAULT_ENTRY;
```

### 2.3 代码完善提示

第一阶段 raw loader 你当前已经有了，重点是验证构建流程：

1. 在 `navy-apps/tests/dummy` 下编译 `dummy`。
2. 在 `nanos-lite` 下执行 `make update`，它会把 dummy 的 raw binary 写入 `build/ramdisk.img`。
3. 在 `nanos-lite` 下执行 `make run`。

如果 loader 正常，控制流会进入 `dummy`。随后你会看到未实现 `int` 指令，因为 dummy 调用了系统调用。
这个错误不是 loader 错，而是下一阶段异常机制还没实现。

## 3. 阶段一：异常机制和 ASYE

### 3.1 为什么系统调用要用异常

系统调用本质上是用户程序请求操作系统代办某件事。真实系统中，用户程序不能直接访问内核数据结构或硬件设备，
否则任何程序都能破坏系统。CPU 通过特权级隔离用户态和内核态，用户程序需要通过一条受控入口进入内核。

i386/Linux 传统上用 `int $0x80` 触发系统调用。它是一条软件中断指令：

```text
用户程序把系统调用号和参数放入寄存器
  -> 执行 int $0x80
  -> CPU 查 IDT[0x80]
  -> 跳到内核注册好的入口
  -> 内核处理
  -> iret 回到用户程序
```

PA3 不实现真实特权级切换，所有程序实际都在 ring 0，但仍模拟异常控制流。这样你能理解操作系统服务的入口机制，
也为后续分页、进程和设备打基础。

### 3.2 IDT、IDTR、GateDesc 为什么成立

CPU 遇到异常后需要知道跳到哪里。i386 用 IDT，也就是中断描述符表。

- IDT 是内存中的数组。
- 数组下标是异常号/中断号，例如 `0x80`。
- 元素是门描述符，里面记录处理入口地址。
- IDTR 是 CPU 内部寄存器，记录 IDT 的起始地址和长度。
- `lidt` 指令把内存中的 IDT 描述符加载到 IDTR。

在 AM 侧，`nexus-am/am/arch/x86-nemu/src/asye.c` 负责准备 IDT：

```c
static GateDesc idt[NR_IRQ];
idt[i] = GATE(..., vecnull, ...);
idt[0x80] = GATE(..., vecsys, ...);
set_idt(idt, sizeof(idt));
```

`set_idt()` 在 `nexus-am/am/arch/x86-nemu/include/x86.h` 中用内联汇编执行 `lidt`。
因此 NEMU 必须实现 `lidt`，否则 AM 初始化 ASYE 时无法设置 IDTR。

在 NEMU 侧，`nemu/include/memory/mmu.h` 已经定义了简化版 `GateDesc`：

```c
typedef union GateDescriptor {
  struct {
    uint32_t offset_15_0  : 16;
    uint32_t dont_care0   : 16;
    uint32_t dont_care1   : 15;
    uint32_t present      : 1;
    uint32_t offset_31_16 : 16;
  };
  uint32_t val;
} GateDesc;
```

这里 “简化” 的原因是 PA3 暂不实现完整保护机制，只需要 `present` 和入口地址 `offset`。

### 3.3 NEMU 中应该补哪些状态

为了模拟异常，`CPU_state` 需要多保存：

- `cs`：代码段寄存器。PA 不实现分段，但 QEMU 差分测试需要这个字段。
- `eflags.val`：已有，异常压栈和 `iret` 都要用它。
- `idtr`：保存 IDT 基地址和 limit。

`nemu/src/monitor/monitor.c` 的 `restart()` 已经把 `eflags.val` 初始化为 `0x2`。
PDF 提到还要把 `cs` 初始化为 `8`，这是因为 AM 的 `KSEL(SEG_KCODE)` 一般对应内核代码段选择子 `0x8`。

IDTR 通常可以定义成类似：

```c
struct {
  uint16_t limit;
  uint32_t base;
} idtr;
```

`lidt` 的操作数是 6 字节内存：前 2 字节 limit，后 4 字节 base。
所以 `exec_lidt` 要从 `id_dest->addr` 指向的内存读取这 6 字节，并写入 CPU 的 IDTR 字段。

### 3.4 `raise_intr(NO, ret_addr)` 为什么要这样写

当执行 `int $0x80` 时，硬件会做这些事：

1. 把 `EFLAGS` 压栈。
2. 把 `CS` 压栈。
3. 把返回地址 `EIP` 压栈。对 `int` 来说，返回地址应该是 `int` 指令之后的地址。
4. 读取 `IDTR.base + NO * sizeof(GateDesc)` 处的门描述符。
5. 检查 `present` 位。
6. 把门描述符的高低 offset 拼成目标地址。
7. 设置 `cpu.eip = target`。

这就是 `raise_intr(uint8_t NO, vaddr_t ret_addr)` 的职责。

为什么 `ret_addr` 不能随便用当前 `cpu.eip`？因为在 NEMU 的执行框架中，helper 运行时会通过 `decoding.seq_eip`
记录“顺序执行的下一条指令地址”。`int` 的返回地址应当是 `decoding.seq_eip`，否则 `iret` 后会重新执行 `int`，
造成死循环。

读取 IDT 要用 `vaddr_read()`，这是 PDF 明确要求。理由是 IDT 是 CPU 通过虚拟地址机制访问的结构；
PA3 前期不开分页时虚拟地址等于物理地址，但代码接口仍应该表达“CPU 读虚拟地址”。

### 3.5 `int` 和 `iret` 的职责

`exec_int` 不应该自己展开异常处理细节，而应调用：

```c
raise_intr(id_dest->val, decoding.seq_eip);
```

这样后续外部设备中断也能复用 `raise_intr()`。

`exec_iret` 要和 `raise_intr()` 压栈顺序反过来：

```text
栈顶 -> EIP, CS, EFLAGS
```

所以 `iret` 需要依次 pop 到：

```c
cpu.eip
cpu.cs
cpu.eflags.val
```

注意：普通指令执行结束后 NEMU 通常会把 `cpu.eip` 更新成 `decoding.seq_eip`。控制流指令和异常返回类指令要确保执行框架最终使用的是跳转后的地址。
如果项目已有 `decoding.jmp_eip` 机制，要按现有控制流 helper 的模式处理。

### 3.6 trap frame 和 `_RegSet`

硬件只保存 `EFLAGS/CS/EIP`。但内核处理异常时会使用通用寄存器，如果不保存，用户程序现场会被破坏。
所以 `nexus-am/am/arch/x86-nemu/src/trap.S` 继续用软件保存：

```asm
vecsys:  pushl $0;  pushl $0x80; jmp asm_trap
asm_trap:
  pushal
  pushl %esp
  call irq_handle
  addl $4, %esp
  popal
  addl $8, %esp
  iret
```

最终栈上形成 trap frame。`pushl %esp` 看起来怪，其实是把“trap frame 的起始地址”作为 C 函数参数传给
`irq_handle(_RegSet *tf)`。C 函数并不知道汇编刚才压了哪些东西，必须有人把指针告诉它。

`pushal` 在 i386 中按这个顺序压栈：

```text
EAX, ECX, EDX, EBX, original ESP, EBP, ESI, EDI
```

由于栈向低地址增长，`pushal` 后当前 `%esp` 指向最后压入的 `EDI`。因此 `_RegSet` 的结构体字段顺序必须按照
从当前栈顶向高地址排列：

```text
edi, esi, ebp, esp, ebx, edx, ecx, eax, irq, error_code, eip, cs, eflags
```

你的当前 `arch.h` 顺序是：

```c
uintptr_t esi, ebx, eax, eip, edx, error_code, eflags, ecx, cs, esp, edi, ebp;
int irq;
```

这明显和 trap frame 不匹配。后果是 `tf->irq`、`tf->eax` 等都会读到错误位置，系统调用分发会乱。

### 3.7 `SYSCALL_ARGx` 宏变量从哪里来

`navy-apps/libs/libos/src/nanos.c` 中：

```c
asm volatile("int $0x80": "=a"(ret): "a"(type), "b"(a0), "c"(a1), "d"(a2));
```

含义是：

- 输入 `"a"(type)`：系统调用号放进 `eax`。
- 输入 `"b"(a0)`：第一个参数放进 `ebx`。
- 输入 `"c"(a1)`：第二个参数放进 `ecx`。
- 输入 `"d"(a2)`：第三个参数放进 `edx`。
- 输出 `"=a"(ret)`：系统调用返回值从 `eax` 取回。

所以在 `_RegSet *r` 中：

```c
#define SYSCALL_ARG1(r) ((r)->eax)
#define SYSCALL_ARG2(r) ((r)->ebx)
#define SYSCALL_ARG3(r) ((r)->ecx)
#define SYSCALL_ARG4(r) ((r)->edx)
```

这里 ARG1 是系统调用号，不是业务参数。业务参数从 ARG2 开始。

### 3.8 `popa` 的易错点

`popa` 和 `pusha` 对应，但不会恢复 `ESP`。i386 规定 `popa` 会跳过栈中保存的 original ESP。

正确概念顺序是：

```text
pop EDI
pop ESI
pop EBP
discard saved ESP
pop EBX
pop EDX
pop ECX
pop EAX
```

你当前 `nemu/src/cpu/exec/data-mov.c` 中的 `popa` 直接从 `EBP` 后 pop 到 `EBX`，少了“丢弃 saved ESP”的步骤。
如果不修，`trap.S` 的 `popal` 会把通用寄存器恢复错。

## 4. 阶段一：系统调用分发

### 4.1 事件如何从 AM 到 Nanos-lite

`_asye_init()` 注册的回调来自 `nanos-lite/src/irq.c`：

```c
void init_irq(void) {
  _asye_init(do_event);
}
```

异常发生后：

```text
NEMU raise_intr
  -> vecsys
  -> asm_trap
  -> irq_handle(tf)
  -> 根据 tf->irq 生成 _Event
  -> H(ev, tf)，也就是 do_event(ev, tf)
```

`nexus-am/am/arch/x86-nemu/src/asye.c` 中已经把 `irq == 0x80` 映射为 `_EVENT_SYSCALL`。
因此 `nanos-lite/src/irq.c` 中应该识别 `_EVENT_SYSCALL`，然后调用 `do_syscall(r)`。

### 4.2 `SYS_none` 为什么返回 1

`dummy` 先触发 `SYS_none`。这是 PA3 约定的空系统调用，用来测试完整路径。

处理系统调用的最后一步是设置返回值。由于 libos 的内联汇编从 `eax` 取返回值，而系统调用号也放在 `eax`，
所以内核要把返回值写回 `r->eax`，即 `SYSCALL_ARG1(r)` 对应的字段。

实现思路：

```c
switch (a[0]) {
  case SYS_none:
    r->eax = 1;
    break;
}
```

或者用可写宏时写成 `SYSCALL_ARG1(r) = 1`。

### 4.3 `SYS_exit`

`dummy` 的 `main()` 返回后，`navy-apps/libs/libc/src/start.c` 会调用 `exit()`，最后走到 libos 的 `_exit()`。
`_exit()` 触发 `SYS_exit`。

`SYS_exit` 的业务参数是退出状态，来自 `ebx`，即 `SYSCALL_ARG2(r)`。
Nanos-lite 里可以直接：

```c
_halt(status);
```

这样 NEMU 最终打印 GOOD TRAP 或 BAD TRAP。

## 5. 阶段二：`write`、`hello` 和用户态库

### 5.1 为什么 `printf` 需要 `write`

用户程序中的 `printf()` 是 libc 函数，不是系统调用。它负责格式化字符串，但最终输出仍要调用底层写接口。
在 Navy-apps 中，这条链大致是：

```text
printf
  -> newlib stdio 内部缓冲
  -> write(fd, buf, len)
  -> _write(fd, buf, len)
  -> _syscall_(SYS_write, fd, buf, len)
  -> int $0x80
  -> Nanos-lite do_syscall
```

因此要让 `hello` 正常输出，必须同时补两边：

- 用户态 `navy-apps/libs/libos/src/nanos.c` 的 `_write()` 调 `_syscall_()`。
- 内核态 `nanos-lite/src/syscall.c` 的 `SYS_write` 分支。

### 5.2 `SYS_write` 的参数来源

`write(int fd, const void *buf, size_t count)` 映射到：

```text
eax = SYS_write
ebx = fd
ecx = buf
edx = count
```

所以在内核中：

```c
int fd = SYSCALL_ARG2(r);
void *buf = (void *)SYSCALL_ARG3(r);
size_t len = SYSCALL_ARG4(r);
```

早期只支持标准输出和标准错误即可：

- `fd == 1`：stdout。
- `fd == 2`：stderr。

输出每个字符可以调用 AM TRM 的 `_putc()`。返回值应为成功写入的字节数 `len`，这符合 `man 2 write`。
如果返回值不对，libc 可能认为写失败或只写了一部分。

后续实现文件系统后，`SYS_write` 应改为调用 `fs_write(fd, buf, len)`，由文件系统统一处理 stdout、stderr、普通文件和 `/dev/fb`。

## 6. 阶段二：堆区、`sbrk` 和 `SYS_brk`

### 6.1 为什么 `printf` 会牵扯到堆

`printf()` 第一次运行时，newlib 可能会申请缓冲区。如果 `_sbrk()` 总是返回 `-1`，malloc 失败，
newlib 会退化成逐字符输出。程序还能跑，但效率低，很多依赖 malloc 的库函数会失败。

用户态堆区的边界叫 program break。链接器提供 `_end` 符号表示程序静态数据结束的位置。
初始时：

```text
program break = &_end
heap size = 0
```

`sbrk(increment)` 的逻辑是：

1. 记住旧 break。
2. 计算新 break = 旧 break + increment。
3. 通过 `SYS_brk(new_break)` 请求内核扩展可用内存。
4. 成功则更新记录并返回旧 break；失败返回 `(void *)-1`。

### 6.2 为什么 Nanos-lite 前期可以总是成功

PA3 前期 Nanos-lite 是单任务，没有真实用户地址空间保护。空闲内存都可以粗略视为用户程序可用。
所以 `nanos-lite/src/mm.c` 的 `mm_brk(uint32_t new_brk)` 可以先直接返回 `0`，表示成功。

以后开启 PTE/多进程时，`mm_brk()` 才需要把新增虚拟页映射到物理页。

### 6.3 实现提示

用户态 `navy-apps/libs/libos/src/nanos.c`：

- 声明 `extern char _end;`。
- 用 static 变量记录当前 break。
- 第一次调用时初始化为 `&_end`。
- 调用 `_syscall_(SYS_brk, new_brk, 0, 0)`。
- 成功返回旧 break，失败返回 `(void *)-1`。

内核态 `nanos-lite/src/syscall.c`：

- `SYS_brk` 参数来自 `SYSCALL_ARG2(r)`。
- 调用 `mm_brk(new_brk)`。
- 把返回值写回 `eax`。

调试 `_sbrk()` 时不要用 `printf()`，因为 `printf()` 可能再次调用 malloc，造成递归。可以用 `write()` 或直接暂时不打印。

## 7. 阶段二：简易文件系统

### 7.1 为什么需要文件系统

ramdisk 只是一个字节序列。只有一个程序时，loader 可以从 offset 0 读全部内容。
但当 ramdisk 里有多个文件，用户程序不应该知道每个文件在 ramdisk 的偏移。

文件系统提供的抽象是：

```text
文件名 -> 文件描述符 -> 文件表项 -> ramdisk offset/size/open_offset
```

Nanos-lite 的简易文件系统有意做得很简单：

- 文件数量固定。
- 文件大小固定。
- 不创建新文件。
- 没有真实目录，`/bin/hello` 整体就是文件名字符串。
- 普通文件在 ramdisk 中连续存放。

### 7.2 Makefile 如何生成文件表

`nanos-lite/Makefile` 中有两种 ramdisk 更新方式：

- `update-ramdisk-objcopy`：只放一个 dummy raw binary，适合 PA3 起步。
- `update-ramdisk-fsimg`：编译 Navy-apps，把 `navy-apps/fsimg` 下所有文件打包进 ramdisk，并生成 `src/files.h`。

`src/files.h` 的每一行形如：

```c
{"/bin/hello", size, disk_offset},
```

这些条目被 `nanos-lite/src/fs.c` 包含进 `file_table`：

```c
static Finfo file_table[] = {
  stdin/stdout/stderr 占位,
  /dev/fb,
  /dev/events,
  /proc/dispinfo,
#include "files.h"
};
```

### 7.3 `Finfo` 为什么需要 `open_offset`

当前 `Finfo` 只有：

```c
char *name;
size_t size;
off_t disk_offset;
```

但 `read(fd, buf, len)` 需要知道“从文件当前哪里开始读”。所以需要添加：

```c
off_t open_offset;
```

每读/写一次，`open_offset` 前进实际读/写长度。`lseek()` 可以修改它。

真实 OS 中 open offset 属于“打开文件对象”，不是文件本身；同一个文件被打开两次应该有两个 offset。
Nanos-lite 为简化直接放进文件表，因为 PA3 单任务场景足够用。

### 7.4 `fs_open`

`fs_open(pathname, flags, mode)`：

- 遍历 `file_table`。
- 找到名字相同的表项。
- 将该表项 `open_offset = 0`。
- 返回数组下标作为 fd。
- 找不到就 assert，因为简易 FS 不支持创建新文件。

`flags/mode` 可以忽略，因为 PA3 假设已有文件都可读写。

### 7.5 `fs_read`

普通文件读取：

```text
剩余字节 = file.size - file.open_offset
实际读取 = min(len, 剩余字节)
ramdisk_read(buf, file.disk_offset + file.open_offset, 实际读取)
file.open_offset += 实际读取
return 实际读取
```

边界为什么重要：文件大小固定，不能让读跨到下一个文件的 ramdisk 区域。

特殊文件：

- `FD_STDIN` 可以先返回 0。
- `FD_EVENTS` 应重定向到 `events_read()`。
- `FD_DISPINFO` 应重定向到 `dispinfo_read()`。

### 7.6 `fs_write`

普通文件写入类似读取：

```text
剩余空间 = file.size - file.open_offset
实际写入 = min(len, 剩余空间)
ramdisk_write(buf, file.disk_offset + file.open_offset, 实际写入)
file.open_offset += 实际写入
return 实际写入
```

特殊文件：

- `FD_STDOUT/FD_STDERR`：逐字节 `_putc()`，返回 `len`。
- `FD_FB`：重定向到 `fb_write(buf, open_offset, len)`，更新 `open_offset`，返回 `len`。
- `FD_STDIN` 一般忽略。

### 7.7 `fs_lseek`

`lseek(fd, offset, whence)` 的 `whence`：

- `SEEK_SET`：新 offset = `offset`。
- `SEEK_CUR`：新 offset = `open_offset + offset`。
- `SEEK_END`：新 offset = `size + offset`。

新 offset 必须在 `[0, size]` 内。成功后更新 `open_offset` 并返回新 offset。

### 7.8 `loader` 改用文件系统

当 ramdisk 里有多个文件后，loader 不应再读整个 ramdisk。

应改成：

```text
fd = fs_open(filename, 0, 0)
size = fs_filesz(fd)
fs_read(fd, DEFAULT_ENTRY, size)
fs_close(fd)
return DEFAULT_ENTRY
```

`main()` 中调用：

```c
loader(NULL, "/bin/hello");
```

以后切换用户程序只改文件名，不必改变 ramdisk 打包规则。

## 8. 阶段三：一切皆文件和设备文件

### 8.1 为什么设备也可以是文件

Unix 的“一切皆文件”不是说所有东西都存储在磁盘，而是说很多对象都可以抽象成“字节序列 + read/write/lseek”。

PA3 中：

- 屏幕显存是一段像素字节序列：`/dev/fb`。
- 键盘/时钟事件是文本事件流：`/dev/events`。
- 屏幕尺寸信息是文本：`/proc/dispinfo`。

这样用户程序和库只需要使用标准文件接口，不必知道底层是 ramdisk、VGA 还是键盘。

### 8.2 `/proc/dispinfo`

`navy-apps/libs/libndl/src/ndl.c` 会打开 `/proc/dispinfo` 并解析：

```text
WIDTH: 400
HEIGHT: 300
```

Nanos-lite 侧要在 `init_device()` 中调用 `_ioe_init()` 后，读取 AM 的 `_screen.width/_screen.height`，
格式化到 `dispinfo[128]`。

`dispinfo_read(buf, offset, len)` 则从这个字符串的 `offset` 开始复制最多 `len` 字节到 `buf`。
边界不能超过字符串长度。

### 8.3 `/dev/fb`

NDL 的绘制流程在 `navy-apps/libs/libndl/src/ndl.c`：

```text
NDL_OpenDisplay
  -> fopen("/proc/dispinfo")
  -> fopen("/dev/fb")

NDL_DrawRect
  -> 写入用户态 canvas

NDL_Render
  -> 对每一行:
       fseek(fbdev, ((i + pad_y) * screen_w + pad_x) * 4, SEEK_SET)
       fwrite(canvas row, 4, canvas_w, fbdev)
```

所以 Nanos-lite 的 `/dev/fb` 必须支持：

- `lseek`：定位到某个像素字节偏移。
- `write`：把一段像素写到屏幕。

`init_fs()` 要设置 `/dev/fb` 的 size：

```text
screen_width * screen_height * sizeof(uint32_t)
```

`fb_write(buf, offset, len)` 的关键是从字节 offset 还原屏幕坐标：

```text
pixel_index = offset / 4
x = pixel_index % screen_width
y = pixel_index / screen_width
pixel_count = len / 4
```

如果 NDL 每次写一整行，通常 `len = canvas_w * 4`，可直接：

```c
_draw_rect(buf, x, y, len / 4, 1);
```

更稳妥的实现要考虑跨行写入：把 `len / 4` 个像素按屏幕宽度拆成多段，逐行调用 `_draw_rect()`。

AM 的 `_draw_rect()` 在 `nexus-am/am/arch/x86-nemu/src/ioe.c`，它把像素复制到 AM 约定的 framebuffer 地址。
NEMU 的 VGA 设备再负责显示。

### 8.4 `/dev/events`

NDL 的事件读取在 `NDL_WaitEvent()`：

- 读到 `kd KEY\n` 或 `ku KEY\n`，解析为按键事件。
- 读到 `t 1234\n`，解析为时间事件。

Nanos-lite 的 `events_read(buf, len)` 应：

1. 先调用 `_read_key()`。
2. 如果有键盘事件，格式化为 `kd NAME\n` 或 `ku NAME\n`。
3. 如果没有键盘事件，再返回时间事件 `t %d\n`，时间来自 `_uptime()`。
4. 返回实际写入长度。

为什么先键盘后时钟？因为时钟事件永远可以生成。如果总是先返回时钟，用户程序可能永远读不到按键。

按键名来源：

```c
static const char *keyname[256] = {
  [_KEY_NONE] = "NONE",
  _KEYS(NAME)
};
```

`_read_key()` 返回值通常带有 keydown mask，需要用 AM 中的宏判断按下/松开，并取出 key code。
具体宏在 AM 头文件中定义。

## 9. 系统调用最终应该怎样统一

当文件系统完成后，`nanos-lite/src/syscall.c` 不应该每个系统调用都自己处理设备细节。
建议结构是：

```text
SYS_open  -> fs_open(path, flags, mode)
SYS_read  -> fs_read(fd, buf, len)
SYS_write -> fs_write(fd, buf, len)
SYS_lseek -> fs_lseek(fd, offset, whence)
SYS_close -> fs_close(fd)
SYS_brk   -> mm_brk(new_brk)
SYS_exit  -> _halt(status)
SYS_none  -> 1
```

这样 Nanos-lite 的分层更清楚：

- syscall 层：只做参数取出和分发。
- fs 层：统一文件描述符语义。
- device 层：实现设备文件内容。
- ramdisk 层：只负责字节读写。

用户态 `navy-apps/libs/libos/src/nanos.c` 也要对应补齐：

```text
_open  -> _syscall_(SYS_open, path, flags, mode)
_read  -> _syscall_(SYS_read, fd, buf, count)
_write -> _syscall_(SYS_write, fd, buf, count)
_close -> _syscall_(SYS_close, fd, 0, 0)
_lseek -> _syscall_(SYS_lseek, fd, offset, whence)
_sbrk  -> SYS_brk
```

## 10. 推荐实现顺序和验证点

### 10.1 raw loader

目标：`dummy` 能执行到 `int`。

验证现象：出现未实现 `int` 指令或进入异常机制相关 TODO。

### 10.2 NEMU 异常指令和 AM trap frame

需要实现：

- CPU state 增加 `cs/idtr`。
- `restart()` 初始化 `cs = 8`，`eflags = 0x2`。
- `lidt`。
- `raise_intr()`。
- `int`。
- `pusha/popa` 正确性，尤其 `popa` 跳过 saved ESP。
- `_RegSet` 顺序。
- `iret`。
- `SYSCALL_ARGx`。
- `HAS_ASYE` 打开。

验证现象：能进入 `nanos-lite/src/irq.c`，最初可能 panic `Unhandled event ID = 8`。

### 10.3 `SYS_none` 和 `SYS_exit`

需要实现：

- `do_event()` 识别 `_EVENT_SYSCALL`。
- `do_syscall()` 支持 `SYS_none` 和 `SYS_exit`。

验证现象：运行 dummy 出现 GOOD TRAP。

### 10.4 `SYS_write` 和 hello

需要实现：

- libos `_write()`。
- Nanos-lite `SYS_write`。
- 切换 ramdisk 或 loader 程序为 hello。

验证现象：能看到 hello 输出。若没有 `brk/sbrk`，可能逐字符 write，这是正常中间状态。

### 10.5 `SYS_brk` 和 `_sbrk`

验证现象：`printf()` 输出从多次单字符 write 变成较少次数的大块 write。

### 10.6 文件系统和 `/bin/text`

需要实现：

- `update-ramdisk-fsimg` 生成完整 ramdisk 和 `files.h`。
- `Finfo.open_offset`。
- `fs_open/read/write/lseek/close/filesz`。
- `loader()` 用文件名加载。
- syscall 接入 `open/read/write/lseek/close`。
- libos 接入对应系统调用。

验证现象：`/bin/text` 输出 `PASS!!!`。

### 10.7 设备文件和图形/事件

需要实现：

- `init_fs()` 设置 `/dev/fb` size。
- `init_device()` 准备 `dispinfo`。
- `dispinfo_read()`。
- `fb_write()`。
- `events_read()`。
- fs 层重定向 `/dev/fb`、`/dev/events`、`/proc/dispinfo`。

验证：

- `/bin/bmptest` 显示 ProjectN logo。
- `/bin/events` 能输出时间事件和按键事件。
- `/bin/pal` 能进入游戏，避免触发战斗中的浮点计算。

## 11. 常见坑

1. `make update` 忘记执行。  
   Navy-apps 重新编译后，如果不更新 ramdisk，Nanos-lite 仍在运行旧内容。

2. `_RegSet` 顺序不匹配 trap frame。  
   表现为 `irq` 不对、系统调用号不对、返回后寄存器乱。

3. `popa` 没跳过 saved ESP。  
   表现为 `iret` 前现场恢复错，后续崩溃位置很迷惑。

4. `int` 返回地址用错。  
   如果压入当前 `cpu.eip` 而不是 `decoding.seq_eip`，`iret` 后会重复执行 `int`。

5. `SYS_write` 返回值不对。  
   libc 可能重试、报错或输出异常。成功时返回写入字节数。

6. `_sbrk()` 中用 `printf()` 调试。  
   容易递归调用 `_sbrk()`。

7. 文件读写越界。  
   简易 FS 中文件连续存放，越界会读到下一个文件或破坏 ramdisk。

8. `/dev/events` 总是返回时间事件。  
   应先检查键盘，否则按键事件可能被饿死。

9. `/dev/fb` offset 按字节，不是像素。  
   `fseek()` 传入的是字节偏移，计算坐标前要除以 `sizeof(uint32_t)`。

10. `files.h` 不存在。  
    起步 raw loader 阶段 `touch src/files.h` 可能只是空文件。完整文件系统阶段要走 `update-ramdisk-fsimg`。

## 12. 必答题一：PAL 读取游戏存档的完整过程

题目关注：

```text
navy-apps/apps/pal/src/global/global.c 的 PAL_LoadGame()
通过 fread() 读取游戏存档
```

调用链可以这样解释：

1. PAL 代码调用 `fopen()` 打开存档文件，再在 `PAL_LoadGame()` 中调用：

   ```c
   fread(&s, sizeof(SAVEDGAME), 1, fp);
   ```

2. `fread()` 属于 Navy-apps 的 newlib。它面向 `FILE *` 工作，会根据 `FILE` 内部记录的 fd 和缓冲状态，
   最终调用底层 `read()`。

3. `read()` 进入 newlib 的 syscall connector，再调用 libos 中的 `_read(fd, buf, count)`。

4. `navy-apps/libs/libos/src/nanos.c` 的 `_read()` 应执行：

   ```text
   _syscall_(SYS_read, fd, buf, count)
   ```

   内联汇编把：

   ```text
   eax = SYS_read
   ebx = fd
   ecx = buf
   edx = count
   ```

   然后执行 `int $0x80`。

5. NEMU 执行 `int` helper，调用 `raise_intr(0x80, 下一条指令地址)`。`raise_intr()` 保存
   `EFLAGS/CS/EIP`，查 `IDT[0x80]`，跳到 AM 的 `vecsys`。

6. `trap.S` 保存通用寄存器，构造 trap frame，把 `_RegSet *` 传给 `irq_handle()`。

7. AM 的 `irq_handle()` 看到 `tf->irq == 0x80`，生成 `_EVENT_SYSCALL`，调用 Nanos-lite 注册的 `do_event()`。

8. `do_event()` 调用 `do_syscall(r)`。`do_syscall()` 根据 `r->eax == SYS_read` 分发：

   ```text
   fd    = r->ebx
   buf   = r->ecx
   count = r->edx
   ret = fs_read(fd, buf, count)
   r->eax = ret
   ```

9. `fs_read()` 根据 fd 找到 `file_table[fd]`。普通存档文件来自 `files.h`，表项里有：

   ```text
   name, size, disk_offset, open_offset
   ```

   它计算实际可读长度，然后调用：

   ```text
   ramdisk_read(buf, disk_offset + open_offset, read_len)
   ```

10. `ramdisk_read()` 从 Nanos-lite 内嵌的 ramdisk 字节数组复制到用户缓冲区。
    由于 PA3 前期没有用户/内核地址隔离，`buf` 可以直接作为地址使用。

11. 读完后一路返回到 `trap.S`，`popal` 恢复通用寄存器，`iret` 恢复 `EIP/CS/EFLAGS` 回到用户态。
    libos 从 `eax` 得到 read 返回值，newlib 的 `fread()` 据此更新 `FILE` 状态，PAL 得到存档数据。

这一过程体现的分工是：

- PAL 只知道 `fread()`。
- libc 负责 `FILE` 和缓冲。
- libos 负责把 POSIX 风格接口变成系统调用。
- NEMU/AM 负责异常控制流。
- Nanos-lite 负责系统调用语义和文件系统。
- ramdisk 负责实际字节来源。

## 13. 必答题二：PAL 更新屏幕的完整过程

题目关注：

```text
navy-apps/apps/pal/src/hal/hal.c 的 redraw()
通过 NDL_DrawRect() 更新屏幕
```

`redraw()` 中核心调用是：

```c
NDL_DrawRect(fb, 0, 0, W, H);
NDL_Render();
```

完整链路：

1. PAL 把游戏画面渲染到用户态 framebuffer `fb`。

2. `NDL_DrawRect()` 在 `navy-apps/libs/libndl/src/ndl.c` 中，并不立刻写设备，而是把像素复制到 NDL 的用户态
   `canvas`：

   ```text
   canvas[(i + y) * canvas_w + (j + x)] = pixels[i * w + j]
   ```

3. `NDL_Render()` 负责真正提交到显示设备。它逐行：

   ```text
   fseek(fbdev, ((i + pad_y) * screen_w + pad_x) * 4, SEEK_SET)
   fwrite(&canvas[i * canvas_w], 4, canvas_w, fbdev)
   ```

   这里 `fbdev` 是 `NDL_OpenDisplay()` 中打开的 `/dev/fb`。

4. `fseek()` 经 libc/libos 触发 `SYS_lseek`，进入 Nanos-lite 的 `fs_lseek()`。
   对 `/dev/fb` 来说，`open_offset` 被设置为目标字节偏移。

5. `fwrite()` 经 libc/libos 触发 `SYS_write`，进入 Nanos-lite 的 `fs_write()`。
   `fs_write()` 发现 fd 是 `/dev/fb`，不写 ramdisk，而是调用：

   ```text
   fb_write(buf, open_offset, len)
   ```

6. `fb_write()` 把字节 offset 转成屏幕坐标：

   ```text
   pixel_index = offset / 4
   x = pixel_index % screen_width
   y = pixel_index / screen_width
   ```

   然后调用 AM IOE：

   ```text
   _draw_rect(pixels, x, y, w, h)
   ```

7. `nexus-am/am/arch/x86-nemu/src/ioe.c` 的 `_draw_rect()` 把像素复制到 AM 约定的 framebuffer 地址：

   ```text
   fb[(y + row) * _screen.width + x]
   ```

8. 这个 framebuffer 地址在 NEMU 中映射到 VGA 设备。NEMU 的 VGA 设备在刷新时把显存内容更新到窗口。

这一过程体现的抽象是：

- PAL 只知道 SDL/NDL 风格的画图接口。
- NDL 把图形接口转成 `/dev/fb` 的文件写入。
- libc/libos 把 `fseek/fwrite` 转成系统调用。
- Nanos-lite 把 `/dev/fb` 文件写入重定向到 AM IOE。
- AM 把矩形绘制变成对 framebuffer 的内存写。
- NEMU 设备模型把 framebuffer 显示出来。

## 14. 一句话总图

PA3 的核心不是“补几个函数”，而是搭出这条因果链：

```text
用户程序需要服务
  -> libc 提供友好函数
  -> libos 按约定把参数放入寄存器
  -> int $0x80 进入异常控制流
  -> NEMU 模拟硬件保存现场和跳转
  -> AM 把硬件现场包装成事件
  -> Nanos-lite 根据系统调用号分发
  -> 文件系统/设备文件提供统一资源抽象
  -> AM/NEMU 完成真实输出、输入、显示和存储访问
  -> iret 回到用户程序，好像函数调用刚返回一样
```

把这条链想通之后，每个变量的位置都不再神秘：

- 系统调用号来自 `eax`。
- 三个参数来自 `ebx/ecx/edx`。
- 返回值回到 `eax`。
- trap frame 的字段来自硬件压栈、`vecsys` 压栈和 `pushal`。
- 文件 fd 是 `file_table` 下标。
- 文件内容位置来自 `disk_offset + open_offset`。
- framebuffer 坐标来自 `/dev/fb` 的字节 offset。
- 屏幕大小来自 AM 的 `_screen`，通过 `/proc/dispinfo` 暴露给用户程序。

这就是 PA3 的整条骨架。

## 15. 实验实现指导清单：按文件补什么

这一章是施工图。建议你每完成一个小阶段就运行一次测试，不要一次性把所有文件都改完。
PA3 的错误常常不是单点错误，而是“寄存器约定、trap frame 顺序、系统调用返回值”其中一处错位后引发后续连锁崩溃。

### 15.1 开始前：确认构建目标和环境

在 PA3 中，Nanos-lite 应该跑在 NEMU 上，常用命令是：

```bash
cd /workspace/nanos-lite
make ARCH=x86-nemu run
```

如果你直接执行：

```bash
make run
```

看到：

```text
Building nanos-lite [native]
```

说明你在编译 native 版本。这不是 PA3 的主路径。native 版本会包含宿主系统头文件，例如 `<unistd.h>`，
从而可能提前定义 `SEEK_SET/SEEK_CUR/SEEK_END`，和 `nanos-lite/include/fs.h` 里的枚举冲突。

这个报错的原因是：

```c
enum {SEEK_SET, SEEK_CUR, SEEK_END};
```

被预处理器里的宏替换成了类似：

```c
enum {0, 1, 2};
```

所以编译器报 `expected identifier before numeric constant`。
实验主线里优先用 `ARCH=x86-nemu`。如果你确实要兼容 native，可以把 `fs.h` 中这段改成：

```c
#ifndef SEEK_SET
enum { SEEK_SET, SEEK_CUR, SEEK_END };
#endif
```

但不要把这个问题误判成 PA3 的系统调用或文件系统逻辑错误。

同时确认这些环境变量指向正确目录：

```bash
echo $NEMU_HOME
echo $AM_HOME
echo $NAVY_HOME
```

它们通常应分别指向当前仓库中的 `nemu`、`nexus-am`、`navy-apps`。

### 15.2 第一关：raw loader 跑到 `int $0x80`

目标：让 `dummy` 被加载到 `0x4000000` 并开始执行。

涉及文件：

- `nanos-lite/src/loader.c`
- `nanos-lite/Makefile`
- `navy-apps/tests/dummy/dummy.c`

`nanos-lite/src/loader.c` 要补的行为：

```text
从 ramdisk offset 0 读取整个 ramdisk
复制到 DEFAULT_ENTRY
返回 DEFAULT_ENTRY
```

变量来源：

- `DEFAULT_ENTRY` 是 PA3 约定的用户程序链接地址，当前是 `0x4000000`。
- `ramdisk_read()` 来自 `nanos-lite/src/ramdisk.c`。
- `get_ramdisk_size()` 来自 `nanos-lite/src/ramdisk.c`。

提示性代码形状：

```c
uintptr_t loader(_Protect *as, const char *filename) {
  (void)as;
  (void)filename;
  ramdisk_read(DEFAULT_ENTRY, 0, get_ramdisk_size());
  return (uintptr_t)DEFAULT_ENTRY;
}
```

构建验证：

```bash
cd /workspace/navy-apps/tests/dummy
make ISA=x86

cd /workspace/nanos-lite
make ARCH=x86-nemu update
make ARCH=x86-nemu run
```

预期现象：

- 如果 loader 正确，程序会执行到 `dummy` 中的系统调用。
- 接下来可能因为 `int` 未实现而报错。这是正常推进点，说明 loader 已经工作。

### 15.3 第二关：NEMU 支持异常入口

目标：让 `int $0x80` 能通过 IDT 跳到 AM 的 `vecsys`。

涉及文件：

- `nemu/include/cpu/reg.h`
- `nemu/src/monitor/monitor.c`
- `nemu/src/cpu/exec/system.c`
- `nemu/src/cpu/intr.c`
- `nemu/include/memory/mmu.h`

#### `nemu/include/cpu/reg.h`

要补的内容：

```text
在 CPU_state 中加入 cs
在 CPU_state 中加入 idtr 的 base 和 limit
```

原因：

- `raise_intr()` 压栈时需要保存 `CS`。
- `lidt` 要把 IDT 信息写进 CPU 状态。
- `raise_intr()` 要通过 `cpu.idtr.base` 找到 IDT。

提示性结构：

```c
uint32_t cs;
struct {
  uint32_t base;
  uint16_t limit;
} idtr;
```

不要把 `idtr` 只定义成 `intr.c` 的局部静态变量，否则 `exec_lidt()` 和 `raise_intr()` 不容易共享同一个 CPU 状态。

#### `nemu/src/monitor/monitor.c`

在 `restart()` 中补初始化：

```text
cpu.eip = ENTRY_START
cpu.eflags.val = 0x2
cpu.cs = 8
```

`eflags = 0x2` 是 i386 约定的保留位状态。`cs = 8` 是为了和 AM 里 `KSEL(SEG_KCODE)` 对应，也方便差分测试。

#### `nemu/src/cpu/exec/system.c`

需要补三个 helper：

1. `lidt`
2. `int`
3. `iret`

`lidt` 的输入来自译码阶段给出的 `id_dest->addr`。它指向内存中的 6 字节描述符：

```text
低 2 字节：limit
高 4 字节：base
```

提示性行为：

```text
cpu.idtr.limit = vaddr_read(id_dest->addr, 2)
cpu.idtr.base  = vaddr_read(id_dest->addr + 2, 4)
```

`int` 的行为不要直接写完整中断流程，而是调用：

```text
raise_intr(id_dest->val, decoding.seq_eip)
```

`decoding.seq_eip` 是 `int` 指令之后的地址。这个值会被 `iret` 恢复为返回地址。

`iret` 要做：

```text
pop eip
pop cs
pop eflags
```

如果你的执行框架里控制流 helper 需要设置跳转标记或 `decoding.jmp_eip`，要沿用本项目已有 `jmp/call/ret` 的写法。
不要让普通的顺序更新把 `iret` 设置好的 `cpu.eip` 覆盖掉。

#### `nemu/src/cpu/intr.c`

`raise_intr(uint8_t NO, vaddr_t ret_addr)` 要补：

```text
push EFLAGS
push CS
push ret_addr
从 IDT 中取 GateDesc
检查 present
拼出 offset
设置 cpu.eip = offset
```

变量来源：

- `NO` 来自 `int` 指令的立即数，例如 `0x80`。
- `ret_addr` 来自 `decoding.seq_eip`。
- `cpu.idtr.base` 来自之前 `lidt`。
- `GateDesc` 类型来自 `nemu/include/memory/mmu.h`。

读取门描述符时用：

```text
vaddr_read(cpu.idtr.base + NO * sizeof(GateDesc), 4)
vaddr_read(cpu.idtr.base + NO * sizeof(GateDesc) + 4, 4)
```

然后通过 `offset_15_0` 和 `offset_31_16` 拼接入口地址。

验证现象：

- 第一次实现后，运行 `dummy` 可能进入 `vecsys` 附近。
- 如果 `iret`、`popa`、`_RegSet` 还没对齐，后面会在 `irq.c` 或 `syscall.c` 报错，这是下一关。

### 15.4 第三关：trap frame、`_RegSet` 和 `SYSCALL_ARGx`

目标：让 AM 能正确解释异常现场，Nanos-lite 能拿到系统调用号和参数。

涉及文件：

- `nemu/src/cpu/exec/data-mov.c`
- `nexus-am/am/arch/x86-nemu/src/trap.S`
- `nexus-am/am/arch/x86-nemu/include/arch.h`
- `nexus-am/am/arch/x86-nemu/src/asye.c`

#### `nemu/src/cpu/exec/data-mov.c`

检查 `pusha` 和 `popa`。

`pusha` 顺序应是：

```text
EAX, ECX, EDX, EBX, original ESP, EBP, ESI, EDI
```

`popa` 恢复时必须跳过 saved ESP：

```text
pop EDI
pop ESI
pop EBP
discard saved ESP
pop EBX
pop EDX
pop ECX
pop EAX
```

你当前代码里的 `popa` 如果没有丢弃 saved ESP，会导致后面寄存器整体错位。

#### `nexus-am/am/arch/x86-nemu/include/arch.h`

`_RegSet` 必须和 `trap.S` 构造出来的栈布局一致。当前 `%esp` 指向 trap frame 的最低地址，也就是 `edi`。

推荐字段顺序：

```c
struct _RegSet {
  uintptr_t edi, esi, ebp, esp, ebx, edx, ecx, eax;
  int irq;
  uintptr_t error_code, eip, cs, eflags;
};
```

这里的 `esp` 是 `pusha` 保存的 original ESP，不是当前 trap frame 指针。

`SYSCALL_ARGx` 宏要按 libos 的内联汇编约定写：

```c
#define SYSCALL_ARG1(r) ((r)->eax)
#define SYSCALL_ARG2(r) ((r)->ebx)
#define SYSCALL_ARG3(r) ((r)->ecx)
#define SYSCALL_ARG4(r) ((r)->edx)
```

原因：

```text
eax = syscall number / return value
ebx = arg0
ecx = arg1
edx = arg2
```

验证现象：

- 如果 `_RegSet` 顺序错，`tf->irq` 可能不是 `0x80`。
- 如果 `SYSCALL_ARGx` 错，`do_syscall()` 读到的系统调用号会乱。

### 15.5 第四关：Nanos-lite 分发 `SYS_none` 和 `SYS_exit`

目标：`dummy` 能跑完并 GOOD TRAP。

涉及文件：

- `nanos-lite/src/main.c`
- `nanos-lite/src/irq.c`
- `nanos-lite/src/syscall.c`
- `nanos-lite/src/syscall.h`

#### `nanos-lite/src/main.c`

打开：

```c
#define HAS_ASYE
```

这样 `main()` 会调用 `init_irq()`，最终走到 AM 的 `_asye_init()`，建立 IDT。

#### `nanos-lite/src/irq.c`

`do_event()` 中识别：

```text
_EVENT_SYSCALL -> do_syscall(r)
```

其余事件先保持 panic 即可。

#### `nanos-lite/src/syscall.c`

先实现最小系统调用集合：

```text
SYS_none：返回 1
SYS_exit：取退出码，调用 _halt(status)
```

变量来源：

- 系统调用号：`SYSCALL_ARG1(r)`，也就是 `eax`。
- `SYS_exit` 的状态码：`SYSCALL_ARG2(r)`，也就是 `ebx`。
- 返回值要写回 `eax`。

验证命令：

```bash
cd /workspace/nanos-lite
make ARCH=x86-nemu update
make ARCH=x86-nemu run
```

预期现象：

```text
GOOD TRAP
```

如果出现 `Unhandled event ID = 8`，通常是 `irq.c` 没分发 `_EVENT_SYSCALL`。
如果出现 `Unhandled syscall ID = ...`，说明已经进入 `do_syscall()`，接下来补对应 syscall。

### 15.6 第五关：`hello`、`SYS_write` 和 `SYS_brk`

目标：运行 `/bin/hello`，并让 `printf()` 正常批量输出。

涉及文件：

- `navy-apps/libs/libos/src/nanos.c`
- `nanos-lite/src/syscall.c`
- `nanos-lite/src/mm.c`
- `nanos-lite/Makefile`
- `nanos-lite/src/loader.c`

#### `navy-apps/libs/libos/src/nanos.c`

把 `_write()` 从 `_exit(SYS_write)` 改成真正系统调用：

```text
return _syscall_(SYS_write, fd, buf, count)
```

`_sbrk()` 要维护用户态 program break：

```text
extern char _end
static uintptr_t brk
old_brk = brk
new_brk = brk + increment
如果 SYS_brk(new_brk) 成功，更新 brk 并返回 old_brk
否则返回 (void *)-1
```

#### `nanos-lite/src/syscall.c`

补：

```text
SYS_write
SYS_brk
```

`SYS_write` 参数：

```text
fd    = ebx
buf   = ecx
count = edx
```

早期没有文件系统时，可以先只支持：

```text
fd == 1 或 fd == 2：逐字节 _putc()
返回 count
```

有文件系统后再统一改成：

```text
fs_write(fd, buf, count)
```

`SYS_brk` 参数：

```text
new_brk = ebx
ret = mm_brk(new_brk)
```

#### `nanos-lite/src/mm.c`

PA3 前期：

```text
mm_brk(new_brk) 直接返回 0
```

原因是此时还没有真正隔离用户地址空间，默认用户程序可以使用这段内存。PA4/PTE 阶段再做页映射。

验证：

```bash
cd /workspace/navy-apps/tests/hello
make ISA=x86
```

然后让 Nanos-lite 的 ramdisk 或 loader 加载 hello。

如果仍使用 raw loader，需要把 `nanos-lite/Makefile` 中 `OBJCOPY_FILE` 从 dummy 改成 hello 的构建产物。
如果已经完成文件系统，可以改 `loader(NULL, "/bin/hello")`。

预期现象：

- `hello` 能输出字符串。
- 补好 `_sbrk/SYS_brk` 后，`printf()` 更可能以较大块调用 `write`，而不是逐字符输出。

### 15.7 第六关：完整文件系统

目标：让 loader 能按文件名加载程序，让 `/bin/text` 通过。

涉及文件：

- `nanos-lite/Makefile`
- `nanos-lite/include/fs.h`
- `nanos-lite/src/fs.c`
- `nanos-lite/src/loader.c`
- `nanos-lite/src/syscall.c`
- `navy-apps/libs/libos/src/nanos.c`

#### `nanos-lite/Makefile`

把 `update` 从 raw binary 模式切到 fsimg 模式。

思路：

```text
update 依赖 update-ramdisk-fsimg 和 src/syscall.h
```

`update-ramdisk-fsimg` 会：

```text
编译 navy-apps
把 fsimg 下所有文件打包成 ramdisk.img
生成 src/files.h
```

#### `nanos-lite/include/fs.h`

声明文件系统接口：

```c
int fs_open(const char *pathname, int flags, int mode);
size_t fs_read(int fd, void *buf, size_t len);
size_t fs_write(int fd, const void *buf, size_t len);
off_t fs_lseek(int fd, off_t offset, int whence);
int fs_close(int fd);
size_t fs_filesz(int fd);
```

如果要兼容 native，给 `SEEK_SET` 那段加 `#ifndef SEEK_SET`。

#### `nanos-lite/src/fs.c`

`Finfo` 需要新增：

```c
off_t open_offset;
```

每个函数补什么：

```text
init_fs:
  暂时可空；设备文件阶段再设置 /dev/fb size

fs_open:
  遍历 file_table，strcmp pathname
  找到后 open_offset = 0，返回下标
  找不到 assert

fs_filesz:
  返回 file_table[fd].size

fs_read:
  如果 fd 是 /dev/events 或 /proc/dispinfo，重定向到设备读
  普通文件：从 disk_offset + open_offset 读
  读取长度不能超过文件末尾
  open_offset 前进实际读取长度

fs_write:
  stdout/stderr 用 _putc
  /dev/fb 重定向到 fb_write
  普通文件写 ramdisk
  写入长度不能超过文件末尾
  open_offset 前进实际写入长度

fs_lseek:
  根据 SEEK_SET/SEEK_CUR/SEEK_END 算新 open_offset
  保证范围在 [0, size]
  返回新 offset

fs_close:
  返回 0
```

边界写法提示：

```text
remain = file.size - file.open_offset
actual = len < remain ? len : remain
```

不要让普通文件读写跨过自己的 `size`，否则会读到下一个文件的数据。

#### `nanos-lite/src/loader.c`

改成使用文件系统：

```text
fd = fs_open(filename, 0, 0)
size = fs_filesz(fd)
fs_read(fd, DEFAULT_ENTRY, size)
fs_close(fd)
return DEFAULT_ENTRY
```

`filename` 由 `nanos-lite/src/main.c` 传入，例如：

```c
uint32_t entry = loader(NULL, "/bin/hello");
```

#### `nanos-lite/src/syscall.c`

把系统调用接到文件系统：

```text
SYS_open  -> fs_open
SYS_read  -> fs_read
SYS_write -> fs_write
SYS_lseek -> fs_lseek
SYS_close -> fs_close
```

#### `navy-apps/libs/libos/src/nanos.c`

补用户态封装：

```text
_open  -> SYS_open
_read  -> SYS_read
_write -> SYS_write
_close -> SYS_close
_lseek -> SYS_lseek
```

验证：

```bash
cd /workspace/nanos-lite
make ARCH=x86-nemu update
make ARCH=x86-nemu run
```

把 loader 目标切到：

```text
/bin/text
```

预期现象：

```text
PASS!!!
```

### 15.8 第七关：设备文件 `/dev/fb`、`/dev/events`、`/proc/dispinfo`

目标：让 `bmptest` 显示图片，让 `events` 读到时间和按键，让 PAL 能显示和响应输入。

涉及文件：

- `nanos-lite/src/device.c`
- `nanos-lite/src/fs.c`
- `nexus-am/am/arch/x86-nemu/src/ioe.c`
- `navy-apps/libs/libndl/src/ndl.c`

#### `nanos-lite/src/device.c`

`init_device()`：

```text
调用 _ioe_init()
把 _screen.width/_screen.height 格式化到 dispinfo
格式：WIDTH: %d\nHEIGHT: %d\n
```

`dispinfo_read(buf, offset, len)`：

```text
从 dispinfo + offset 复制 len 字节到 buf
不能超过 strlen(dispinfo)
```

`events_read(buf, len)`：

```text
先 _read_key()
如果有按键：生成 "kd KEY\n" 或 "ku KEY\n"
如果无按键：生成 "t %d\n"，时间来自 _uptime()
返回字符串长度
```

注意：

- 按键名来自 `keyname[]`。
- 要先返回键盘事件，再返回时间事件。
- 写入 `buf` 时不要超过 `len`。

`fb_write(buf, offset, len)`：

```text
offset 是字节偏移
pixel_index = offset / 4
x = pixel_index % _screen.width
y = pixel_index / _screen.width
把 len / 4 个像素画到屏幕
```

如果只处理 NDL 当前的逐行写入，可以调用：

```text
_draw_rect(buf, x, y, len / 4, 1)
```

更稳妥的版本要处理跨行，把一段写入拆成多行 `_draw_rect()`。

#### `nanos-lite/src/fs.c`

`init_fs()`：

```text
file_table[FD_FB].size = _screen.width * _screen.height * sizeof(uint32_t)
```

`fs_read()` 中：

```text
FD_EVENTS   -> events_read
FD_DISPINFO -> dispinfo_read
```

`fs_write()` 中：

```text
FD_FB       -> fb_write
FD_STDOUT   -> _putc
FD_STDERR   -> _putc
```

验证：

```text
loader(NULL, "/bin/bmptest")  应显示 ProjectN 图片
loader(NULL, "/bin/events")   应打印 t/kd/ku 事件
loader(NULL, "/bin/pal")      应能进入游戏
```

PAL 战斗涉及浮点，PA3 阶段先不要用战斗作为通过标准。

### 15.9 第八关：整理最终系统调用表

当你完成文件系统和设备文件后，`do_syscall()` 最终应该接近这个分发结构：

```text
SYS_none:
  ret = 1

SYS_exit:
  _halt(status)

SYS_open:
  ret = fs_open(path, flags, mode)

SYS_read:
  ret = fs_read(fd, buf, len)

SYS_write:
  ret = fs_write(fd, buf, len)

SYS_lseek:
  ret = fs_lseek(fd, offset, whence)

SYS_close:
  ret = fs_close(fd)

SYS_brk:
  ret = mm_brk(new_brk)
```

每个分支最后都要把返回值写回 `r->eax`，否则用户态拿不到系统调用结果。

### 15.10 建议的调试断点和观察点

如果你遇到崩溃，不要只看最后一行 panic。按链路从前往后插 Log。

1. `navy-apps/libs/libos/src/nanos.c`

   观察 `_syscall_()` 前的系统调用号和参数。不要在 `_sbrk()` 里用 `printf()`。

2. `nemu/src/cpu/exec/system.c`

   观察 `exec_int` 是否拿到 `0x80`，`ret_addr` 是否是下一条指令。

3. `nemu/src/cpu/intr.c`

   观察 IDT base、门描述符 present、拼出的 offset。

4. `nexus-am/am/arch/x86-nemu/src/asye.c`

   观察 `tf->irq` 是否为 `0x80`。

5. `nanos-lite/src/irq.c`

   观察 `_EVENT_SYSCALL` 是否进入 `do_syscall()`。

6. `nanos-lite/src/syscall.c`

   观察 `a[0]` 是否是预期系统调用号，返回值是否写回 `eax`。

7. `nanos-lite/src/fs.c`

   观察 fd、文件名、`open_offset`、`disk_offset`、实际读写长度。

### 15.11 阶段通过表

你可以用下面的现象判断自己推进到了哪一步：

```text
loader 正确：
  dummy 能执行到 int 指令

NEMU int/IDT 正确：
  能跳到 vecsys/asm_trap

trap frame 正确：
  irq_handle 看到 irq = 0x80

syscall 分发正确：
  do_syscall 看到 SYS_none，然后 dummy 继续触发 SYS_exit

exit 正确：
  dummy GOOD TRAP

write 正确：
  hello 能输出

brk/sbrk 正确：
  printf 不再大量逐字符 write

文件系统正确：
  /bin/text 输出 PASS!!!

设备文件正确：
  /bin/bmptest 显示图片，/bin/events 输出事件

完整 PA3 主线正确：
  /bin/pal 能启动并显示游戏画面
```
