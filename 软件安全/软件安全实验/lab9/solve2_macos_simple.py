#!/usr/bin/env python3
# macOS ARM64 版本的 solve2.py - 简化版
# 使用 entry_state，但只求一个解

import angr
import claripy

def main():
    p = angr.Project('./issue', load_options={"auto_load_libs": False})

    state = p.factory.entry_state(
        add_options={angr.options.SYMBOLIC_WRITE_ADDRESSES}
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

    # 只求一个解
    return sm.found[0].solver.eval(u)

if __name__ == '__main__':
    result = main()
    print(f"Solution: {result}")
    print(f"Binary: {bin(result)}")

    # 验证
    def check_u(u):
        bits = [0, 0]
        for i in range(8):
            bits[(u & (1 << i)) != 0] += 1
        return bits[0] == bits[1]

    print(f"Verification: {'win' if check_u(result) else 'lose'}")
