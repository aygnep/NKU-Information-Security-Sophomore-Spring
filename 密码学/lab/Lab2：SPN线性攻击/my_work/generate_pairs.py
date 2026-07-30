"""
Generate 8000 known plaintext-ciphertext pairs for the SPN linear cryptanalysis attack.
Output: data/pairs.txt (two lines per pair: plaintext, ciphertext, both 16-bit binary strings)
"""

import random
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spn import encrypt, get_round_keys

MASTER_KEY = int('00111010100101001101011000111111', 2)
NUM_PAIRS = 10000

random.seed(50)
plaintexts = [random.randint(0, 0xFFFF) for _ in range(NUM_PAIRS)] 

os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'), exist_ok=True)
out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'pairs.txt')

with open(out_path, 'w') as f:
    for p in plaintexts:
        c = encrypt(p, MASTER_KEY)
        f.write(format(p, '016b') + '\n')
        f.write(format(c, '016b') + '\n')

print(f"Generated {NUM_PAIRS} pairs -> {out_path}")
keys = get_round_keys(MASTER_KEY)
print(f"K5 (target): {format(keys[4], '016b')} = 0x{keys[4]:04X}")
