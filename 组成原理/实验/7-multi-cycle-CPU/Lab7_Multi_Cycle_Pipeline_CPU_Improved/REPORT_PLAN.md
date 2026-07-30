# 实验报告书写计划

## 1. 报告定位

本报告面向“多周期 CPU 与五级流水线 CPU”实验提交，重点说明：

- 多周期 CPU 的 bug 定位、修复与仿真验证。
- 五级流水线 CPU 的原始程序验证，使用内部写端口和关键内存结果说明执行正确性。
- 五级流水线 CPU 提高要求：使用插入 NOP 的方式解决数据相关，实现 `1+2+...+10` 并写入数据存储器。
- Vivado 工程创建、IP Catalog 使用注意事项、仿真 testbench 使用方法。

## 2. 报告结构

1. 实验目的
2. 实验内容与完成情况
3. 实验原理
   - 多周期 CPU 五阶段复用数据通路
   - 五级流水线 CPU IF/ID/EXE/MEM/WB 并行执行
   - NOP 填充解决数据相关
4. 多周期 CPU 修改与验证
   - 对比 `source_code-default` 和当前工作区源码
   - 说明 `regfile` 中 `$0` 可被写入的发现过程、根因和修复效果
   - 说明组合逻辑中非阻塞赋值造成的仿真不稳定风险
   - 验证 `Mem[0x1C] = 0x00000011`
5. 五级流水线 CPU 修改与验证
   - 同步修复 `regfile` 和访存组合逻辑
   - 原始程序用 `dm_addr/dm_wen/dm_wdata` 作为直接写端口证据
   - IP Catalog 与行为级 `inst_rom.v`/`data_ram.v` 二选一说明
6. 提高要求实现
   - 汇编程序 `sum10_nop.asm`
   - 指令 ROM 文件 `inst_rom_sum10_nop.coe` / `.mif`
   - 仿真结果：`$1 = 0x00000037`，写端口向 `Mem[0x80]` 写入 `0x00000037`
7. 总结

## 3. 证据安排

- 多周期 CPU：
  - `multicycle_pc_wave.png`：分支/跳转 PC 序列正确。
  - `multicycle_runall_pass.png`：`run all` 输出 `PASS: Mem[0x1c] = 00000011`。
- 流水线 CPU 原始程序：
  - 在报告中列出 `dm_addr=0x1c`、`dm_wen=f`、`dm_wdata=0x11` 的写端口证据。
- 流水线 CPU 提高要求：
  - `pipeline_sum10_wave.png`：sum10 波形，能看到最终 PC 循环和 `$1 = 0x37`。
  - `pipeline_sum10_pass.png`：`run all` 输出 sum10 通过。

## 4. 最终文件夹内容

- `report/lab7.tex`：实验报告 LaTeX 源码。
- `report/yibin.sty`：从 lab6 模板复制的样式文件。
- `report/figures/`：报告图片。
- `src/multi_cycle_cpu/`：多周期 CPU 源码与 ROM 初始化文件。
- `src/pipeline_cpu/`：五级流水线 CPU 源码、sum10 程序、testbench 与 ROM 初始化文件。
- `README.md`：提交文件夹说明。
