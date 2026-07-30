#!/usr/bin/env python3
# macOS ARM64 版本的 solve2.py

import angr
import claripy

def hook_demo(state):
    # 在 ARM64 中，我们不需要设置 eax，因为这是 x86 的寄存器
    # 这个 hook 只是演示，实际上什么也不做
    pass

p = angr.Project("./issue", load_options={"auto_load_libs": False})

# hook 0x100000514 处的指令 (str wzr, [sp, #0xc])
# 这相当于清零操作
p.hook(addr=0x100000514, hook=hook_demo, length=4)

# 从 main 函数中间开始执行
state = p.factory.blank_state(
    addr=0x100000534,  # 循环开始处
    add_options={"SYMBOLIC_WRITE_ADDRESSES"}
)

u = claripy.BVS("u", 8)
state.memory.store(0x100008000, u)

sm = p.factory.simulation_manager(state)
sm.explore(find=0x100000590)  # "you win!" 分支地址
st = sm.found[0]
print(repr(st.solver.eval(u)))
