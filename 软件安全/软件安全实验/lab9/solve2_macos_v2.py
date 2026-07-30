#!/usr/bin/env python3
# macOS ARM64 版本的 solve2.py - 改进版

import angr
import claripy

def hook_skip_init(state):
    # 跳过初始化，直接设置循环变量
    # 这里我们只是演示 hook 的使用
    pass

p = angr.Project("./issue", load_options={"auto_load_libs": False})

# 从 main 函数的循环开始处执行
# 0x100000524 是循环判断处
state = p.factory.blank_state(
    addr=0x100000524,
    add_options={"SYMBOLIC_WRITE_ADDRESSES"}
)

u = claripy.BVS("u", 8)
state.memory.store(0x100008000, u)

sm = p.factory.simulation_manager(state)
sm.explore(find=0x100000590)  # "you win!" 分支地址
st = sm.found[0]
print(repr(st.solver.eval(u)))
