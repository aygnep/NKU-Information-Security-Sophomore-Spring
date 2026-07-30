"""
SPN (Substitution-Permutation Network) cipher implementation.

Parameters:
  - Block size: 16 bits
  - Key size: 32 bits -> 5 round keys of 16 bits each
  - Rounds: 4
  - S-box: 4-bit input, 4-bit output
  - P-box: 16-bit bit permutation
"""

SBOX = [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7]
PBOX = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]  # PBOX[i]=j: input bit i -> output bit j

SBOX_INV = [0] * 16
for i, v in enumerate(SBOX):
    SBOX_INV[v] = i


def get_round_keys(master_key: int) -> list:
    """Extract 5 round keys (16 bits each) from a 32-bit master key.
    Ki = bits [(i-1)*4 : (i-1)*4+16] of master_key (MSB first).
    """
    keys = []
    for i in range(5):
        shift = 32 - 16 - i * 4
        keys.append((master_key >> shift) & 0xFFFF)
    return keys


def _apply_sbox(block: int) -> int:
    result = 0
    for i in range(4):
        nibble = (block >> (12 - 4 * i)) & 0xF
        result |= SBOX[nibble] << (12 - 4 * i)
    return result


def _apply_pbox(block: int) -> int:
    """PBOX[i]=j means input bit i (MSB=bit0) goes to output bit j."""
    result = 0
    for i in range(16):
        bit = (block >> (15 - i)) & 1
        j = PBOX[i]
        result |= bit << (15 - j)
    return result


def encrypt(plaintext: int, master_key: int) -> int:
    """Encrypt a 16-bit plaintext with a 32-bit master key."""
    keys = get_round_keys(master_key)
    state = plaintext

    # Rounds 1-3: XOR key -> S-box -> P-box
    for r in range(3):
        state ^= keys[r]
        state = _apply_sbox(state)
        state = _apply_pbox(state)

    # Round 4: XOR K4 -> S-box -> XOR K5 (no P-box)
    state ^= keys[3]
    state = _apply_sbox(state)
    state ^= keys[4]

    return state
