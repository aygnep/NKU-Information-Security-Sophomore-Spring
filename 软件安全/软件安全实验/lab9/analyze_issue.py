#!/usr/bin/env python3
import angr

p = angr.Project('./issue', load_options={"auto_load_libs": False})

# 打印所有符号
print("=== Symbols ===")
for sym in p.loader.main_object.symbols:
    print(f"{sym.name}: {hex(sym.rebased_addr)}")

# 尝试找到 main 函数
print("\n=== Main function ===")
main_addr = p.loader.find_symbol('main')
if main_addr:
    print(f"main at: {hex(main_addr.rebased_addr)}")

# 尝试找到 printf
print("\n=== Looking for 'win' and 'lose' strings ===")
import subprocess
result = subprocess.run(['strings', './issue'], capture_output=True, text=True)
for line in result.stdout.split('\n'):
    if 'win' in line.lower() or 'lose' in line.lower():
        print(f"Found string: {line}")
