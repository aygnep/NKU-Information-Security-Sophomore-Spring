#!/usr/bin/env python3
# 验证解是否正确

def check_u(u):
    bits = [0, 0]
    for i in range(8):
        bits[(u & (1 << i)) != 0] += 1
    return bits[0] == bits[1]

# 测试 solve2_macos.py 得到的解
u = 128
print(f"Testing u = {u}")
print(f"Binary: {bin(u)}")
print(f"Result: {'win' if check_u(u) else 'lose'}")

# 测试所有可能的解
print("\nAll valid u values (0-255):")
valid = []
for u in range(256):
    if check_u(u):
        valid.append(u)
print(f"Total: {len(valid)} solutions")
print(f"Solutions: {valid}")
