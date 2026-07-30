"""
Build and display the Linear Approximation Table (LAT) for the SPN S-box.

LAT[alpha][beta] = #{x in 0..15 : parity(x & alpha) == parity(S[x] & beta)} - 8

The key approximation used in the attack: alpha=6 (0110), beta=11 (1011)
  -> X2 XOR X3 = Y1 XOR Y3 XOR Y4, bias = +4/16 = +1/4
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spn import SBOX

def parity(x: int) -> int:
    x ^= x >> 2
    x ^= x >> 1
    return x & 1

def build_lat():
    lat = [[0] * 16 for _ in range(16)]
    for alpha in range(16):
        for beta in range(16):
            count = sum(1 for x in range(16) if parity(x & alpha) == parity(SBOX[x] & beta))
            lat[alpha][beta] = count - 8
    return lat

lat = build_lat()

print("Linear Approximation Table (LAT[alpha][beta] = count - 8)")
print("alpha\\beta", end="")
for b in range(16):
    print(f"  {b:2d}", end="")
print()
print("-" * 75)
for a in range(16):
    print(f"  {a:2d}      ", end="")
    for b in range(16):
        print(f"  {lat[a][b]:+2d}", end="")
    print()

assert lat[6][11] == 4, f"Expected +4, got {lat[6][11]}"
print(f"\nKey approx: alpha=6 (X2⊕X3), beta=11 (Y1⊕Y3⊕Y4) -> LAT={lat[6][11]:+d} (bias=+1/4)")
print("Assertion passed.")
