#!/usr/bin/env python3
# macOS ARM64 版本的 solve2.py - 使用 hook

import angr
import claripy

def hook_clear_register(state):
    # 演示 hook 的使用：将 w0 寄存器清零
    # 在 ARM64 中，w0 是 32 位寄存器
    state.regs.w0 = 0

p = angr.Project("./issue", load_options={"auto_load_libs": False})

# hook 0x100000514 处的指令 (str wzr, [sp, #0xc])
# 这是初始化 i = 0 的指令
p.hook(addr=0x100000514, hook=hook_clear_register, length=4)

# 从 main 函数开始执行
state = p.factory.entry_state(
    add_options={"SYMBOLIC_WRITE_ADDRESSES"}
)

u = claripy.BVS("u", 8)
state.memory.store(0x100008000, u)

sm = p.factory.simulation_manager(state)

def correct(state):
    try:
        return b'win' in state.posix.dumps(1)
    except:
        return False

sm.explore(find=correct)

st = sm.found[0]
result = st.solver.eval(u)
print(f"Solution: {result}")
print(f"Binary: {bin(result)}")

# 验证
def check_u(u):
    bits = [0, 0]
    for i in range(8):
        bits[(u & (1 << i)) != 0] += 1
    return bits[0] == bits[1]

print(f"Verification: {'win' if check_u(result) else 'lose'}")
