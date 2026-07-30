"""
Linear cryptanalysis attack on the SPN cipher to recover the 5th round key K5.

Linear characteristic (3-round, 1-indexed bits):
  U4,6 XOR U4,8 XOR U4,14 XOR U4,16 XOR P5 XOR P7 XOR P8 = SigmaK (0 or 1)
  Bias: (-1/4)^3 * 2^2 = -1/32  (probability 15/32 or 17/32)

Attack strategy:
  Phase 1: Recover K5 nibbles 2 and 4 (1-indexed) using the above equation.
           Targets S-boxes S42 and S44 in round 4.
  Phase 2: Recover K5 nibbles 1 and 3 (1-indexed) using two more equations.
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spn import SBOX_INV, get_round_keys

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'pairs.txt')
MASTER_KEY = int('00111010100101001101011000111111', 2)

pairs = []
with open(DATA_PATH) as f:
    lines = [l.strip() for l in f if l.strip()]
for i in range(0, len(lines), 2):
    pairs.append((int(lines[i], 2), int(lines[i+1], 2)))

N = len(pairs)
print(f"Loaded {N} pairs")

def bit(x: int, pos: int) -> int:
    """Extract bit at 0-indexed position from MSB of 16-bit value."""
    return (x >> (15 - pos)) & 1

def nibble(x: int, n: int) -> int:
    """Extract nibble n (0=most significant) from 16-bit value."""
    return (x >> (12 - 4 * n)) & 0xF

# ---------------------------------------------------------------------------
# Phase 1: recover K5 nibble index 1 and 3 (0-indexed) = nibbles 2 and 4 (1-indexed)
#
# Linear equation (0-indexed bits):
#   P[4] ^ P[6] ^ P[7] ^ U4[5] ^ U4[7] ^ U4[13] ^ U4[15] = const
#
# U4[5],U4[7]   come from SBOX_INV[C_nibble1 ^ k5_n1]  (bits 1,3 within nibble)
# U4[13],U4[15] come from SBOX_INV[C_nibble3 ^ k5_n3]  (bits 1,3 within nibble)
# ---------------------------------------------------------------------------
print("\n=== Phase 1: recovering K5 nibbles 2 and 4 (1-indexed) ===")
bias1 = [[0] * 16 for _ in range(16)]

for p, c in pairs:
    c_n1 = nibble(c, 1)
    c_n3 = nibble(c, 3)
    p4 = bit(p, 4); p6 = bit(p, 6); p7 = bit(p, 7)
    for k1 in range(16):
        u4_n1 = SBOX_INV[c_n1 ^ k1]
        u4_5 = (u4_n1 >> 2) & 1   # bit 1 within nibble (MSB=bit3)
        u4_7 = (u4_n1 >> 0) & 1   # bit 3 within nibble
        for k3 in range(16):
            u4_n3 = SBOX_INV[c_n3 ^ k3]
            u4_13 = (u4_n3 >> 2) & 1
            u4_15 = (u4_n3 >> 0) & 1
            if (p4 ^ p6 ^ p7 ^ u4_5 ^ u4_7 ^ u4_13 ^ u4_15) == 0:
                bias1[k1][k3] += 1

best_bias1 = -1
best_k1 = best_k3 = 0
for k1 in range(16):
    for k3 in range(16):
        b = abs(bias1[k1][k3] - N // 2)
        if b > best_bias1:
            best_bias1 = b; best_k1 = k1; best_k3 = k3

print(f"Best K5 nibble2={best_k1:04b} ({best_k1}), nibble4={best_k3:04b} ({best_k3})")
print(f"Max bias: {best_bias1}/{N} = {best_bias1/N:.4f}  (expected ~{1/32:.4f})")

# ---------------------------------------------------------------------------
# Phase 2: recover K5 nibble index 0 and 2 (0-indexed) = nibbles 1 and 3 (1-indexed)
#
# Two equations (0-indexed bits):
#   eq1: P[0]^P[1]^P[3] ^ U4[0]^U4[4]^U4[8]^U4[12] = const
#   eq2: P[8]^P[9]^P[11] ^ U4[2]^U4[6]^U4[10]^U4[14] = const
# ---------------------------------------------------------------------------
print("\n=== Phase 2: recovering K5 nibbles 1 and 3 (1-indexed) ===")
bias2a = [[0] * 16 for _ in range(16)]
bias2b = [[0] * 16 for _ in range(16)]

for p, c in pairs:
    c_n0 = nibble(c, 0); c_n1 = nibble(c, 1)
    c_n2 = nibble(c, 2); c_n3 = nibble(c, 3)
    u4_n1 = SBOX_INV[c_n1 ^ best_k1]
    u4_n3 = SBOX_INV[c_n3 ^ best_k3]
    for k0 in range(16):
        u4_n0 = SBOX_INV[c_n0 ^ k0]
        for k2 in range(16):
            u4_n2 = SBOX_INV[c_n2 ^ k2]
            # eq1: MSBs of each nibble
            z1 = (bit(p,0) ^ bit(p,1) ^ bit(p,3)
                  ^ ((u4_n0>>3)&1) ^ ((u4_n1>>3)&1)
                  ^ ((u4_n2>>3)&1) ^ ((u4_n3>>3)&1))
            if z1 == 0:
                bias2a[k0][k2] += 1
            # eq2: bit 2 of each nibble (0-indexed within nibble from MSB)
            z2 = (bit(p,8) ^ bit(p,9) ^ bit(p,11)
                  ^ ((u4_n0>>1)&1) ^ ((u4_n1>>1)&1)
                  ^ ((u4_n2>>1)&1) ^ ((u4_n3>>1)&1))
            if z2 == 0:
                bias2b[k0][k2] += 1

best_bias2 = -1
best_k0 = best_k2 = 0
for k0 in range(16):
    for k2 in range(16):
        b = abs(bias2a[k0][k2] - N//2) + abs(bias2b[k0][k2] - N//2)
        if b > best_bias2:
            best_bias2 = b; best_k0 = k0; best_k2 = k2

print(f"Best K5 nibble1={best_k0:04b} ({best_k0}), nibble3={best_k2:04b} ({best_k2})")

# ---------------------------------------------------------------------------
# Assemble full K5: nibble0 | nibble1 | nibble2 | nibble3
# ---------------------------------------------------------------------------
recovered_k5 = (best_k0 << 12) | (best_k1 << 8) | (best_k2 << 4) | best_k3
true_k5 = get_round_keys(MASTER_KEY)[4]

print(f"\n=== Result ===")
print(f"Recovered K5: {format(recovered_k5, '016b')} = 0x{recovered_k5:04X}")
print(f"True     K5:  {format(true_k5,      '016b')} = 0x{true_k5:04X}")
print(f"Match: {recovered_k5 == true_k5}")
