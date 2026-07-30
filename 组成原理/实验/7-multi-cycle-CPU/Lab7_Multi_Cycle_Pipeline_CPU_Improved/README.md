# Lab7 多周期 CPU 与五级流水线 CPU 实验

## 工程说明

本文件夹整理了本次实验的报告与源码。报告参考 lab6 的 LaTeX 模板风格编写，源码分为多周期 CPU 与五级流水线 CPU 两部分。

## 文件结构

```text
Lab7_Multi_Cycle_Pipeline_CPU_Improved/
├── REPORT_PLAN.md
├── README.md
├── report/
│   ├── lab7.tex
│   ├── yibin.sty
│   └── figures/
│       ├── NKU.png
│       ├── multicycle_pc_wave.png
│       ├── multicycle_runall_pass.png
│       ├── pipeline_timing.png
│       ├── pipeline_sum10_wave.png
│       └── pipeline_sum10_pass.png
└── src/
    ├── multi_cycle_cpu/
    └── pipeline_cpu/
```

## 多周期 CPU

主要修改：

- 修复 `regfile.v`，禁止写入 `$0`。
- 调整访存组合逻辑赋值方式，使 `dm_wen` 和 `dm_wdata` 的仿真行为与组合逻辑语义一致。
- 提供行为级 `inst_rom.v` / `data_ram.v`，用于不依赖旧 CoreGen 库的快速仿真。
- 使用原始测试程序验证，最终检查点为 `Mem[0x1C] = 0x00000011`。

## 五级流水线 CPU

主要修改：

- 同步修复 `regfile.v` 与 `mem.v`。
- 原始程序验证可使用 `tb.v`，通过 `dm_addr/dm_wen/dm_wdata` 判断原始 COE 程序是否正确写入 `Mem[0x1C]`。
- 提高要求使用 `sum10_nop.asm`，通过插入 NOP 解决数据相关，计算 `1+2+...+10 = 55` 并写入 `Mem[0x80]`。

## Bug 取证摘要

本次报告对比了 `/Users/peng/大二下/组成原理/source_code-default` 中的默认源码和当前工作区源码。关键结论：

- 默认 `regfile.v` 的注释写明 register 0 hardwired to 0，但写逻辑只有 `if (wen)`，实际允许写入 `$0`。
- 修改后写逻辑为 `if (wen && waddr != 5'd0)`，读 `$0` 仍由 `default` 分支返回 `0`。
- 默认 `mem.v` 在 `always @(*)` 中使用 `<=` 生成 `dm_wen` 和 `dm_wdata`，修改后改为组合逻辑常用的阻塞赋值 `=`。
- 默认 ROM/RAM 包装依赖旧 CoreGen 库；当前源码保留行为级版本，Vivado IP Catalog 方案下不要与 IP 同时加入工程。

## Vivado 使用注意

如果在 Vivado 中使用 IP Catalog 生成 `inst_rom` 和 `data_ram`，不要同时加入本目录中的行为级 `inst_rom.v` / `data_ram.v`，否则会出现模块重名。行为级文件用于不依赖 IP 的快速仿真和源码留档；IP Catalog 方案下只需加入 CPU 逻辑文件、testbench 和对应的 COE 初始化文件。

## 报告编译

在 `report/` 目录下执行：

```bash
xelatex --shell-escape lab7.tex
```

如果本地没有安装 minted/Pygments，可先提交 `.tex` 源码，或把 `maccode` 代码块改为普通 `verbatim` 环境后再编译。
