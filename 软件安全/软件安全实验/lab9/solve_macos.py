#!/usr/bin/env python3
# macOS ARM64 版本的 solve.py

import angr
import claripy

def main():
    p = angr.Project('./issue', load_options={"auto_load_libs": False})

    state = p.factory.entry_state(
        add_options={angr.options.SYMBOLIC_WRITE_ADDRESSES}
    )

    # macOS ARM64 的 u 地址
    u = claripy.BVS("u", 8)
    state.memory.store(0x100008000, u)

    sm = p.factory.simulation_manager(state)

    def correct(state):
        try:
            return b'win' in state.posix.dumps(1)
        except:
            return False

    def wrong(state):
        try:
            return b'lose' in state.posix.dumps(1)
        except:
            return False

    sm.explore(find=correct, avoid=wrong)

    return sm.found[0].solver.eval_upto(u, 256)

def test():
    good = set()
    for u in range(256):
        bits = [0, 0]
        for i in range(8):
            bits[u & (1 << i) != 0] += 1
        if bits[0] == bits[1]:
            good.add(u)

    res = main()
    print(f"Found {len(res)} solutions")
    print(f"Expected {len(good)} solutions")
    print(f"Match: {set(res) == good}")
    return set(res) == good

if __name__ == '__main__':
    result = main()
    print(f"Solutions: {repr(result)}")
    test()
