#!/usr/bin/env python3
"""演示非满射 S 盒 SPN 的最后一轮密钥恢复。"""

from __future__ import annotations

import argparse
import random
from pathlib import Path


# 例 3.1 使用 4 bit S 盒和 16 bit 分组。这里故意把最后一个输出
# 从 0x7 改成 0x0，使得 S 盒不是满射，0x7 成为不可能的 S 盒输出。
BAD_SBOX = [
    0xE,
    0x4,
    0xD,
    0x1,
    0x2,
    0xF,
    0xB,
    0x8,
    0x3,
    0xA,
    0x6,
    0xC,
    0x5,
    0x9,
    0x0,
    0x0,
]

# 例 3.1 中 pi_p 的 0-based bit 位置表示。
PBOX = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15]

# 五个 16 bit 轮密钥，攻击目标是 ROUND_KEYS[-1]。
ROUND_KEYS = [0x3A94, 0xF0E1, 0xC2B7, 0x6D5A, 0x9E37]
BLOCK_MASK = 0xFFFF
IMAGE_SET = set(BAD_SBOX)


def iter_nibbles(block: int) -> list[int]:
    return [(block >> shift) & 0xF for shift in (12, 8, 4, 0)]


def join_nibbles(values: list[int]) -> int:
    block = 0
    for value in values:
        block = (block << 4) | (value & 0xF)
    return block


def substitute(block: int) -> int:
    return join_nibbles([BAD_SBOX[nibble] for nibble in iter_nibbles(block)])


def permute(block: int) -> int:
    result = 0
    for src, dst in enumerate(PBOX):
        bit = (block >> (15 - src)) & 1
        result |= bit << (15 - dst)
    return result


def encrypt(plaintext: int) -> int:
    state = plaintext & BLOCK_MASK
    for round_index in range(3):
        state ^= ROUND_KEYS[round_index]
        state = substitute(state)
        state = permute(state)
    state ^= ROUND_KEYS[3]
    state = substitute(state)
    return state ^ ROUND_KEYS[4]


def recover_last_round_key(ciphertexts: list[int]) -> tuple[int, list[list[int]], list[set[int]]]:
    candidates_by_pos: list[list[int]] = []
    observed_by_pos: list[set[int]] = []
    recovered_nibbles: list[int] = []

    for pos in range(4):
        observed = {(ct >> (12 - 4 * pos)) & 0xF for ct in ciphertexts}
        candidates = [
            key_guess
            for key_guess in range(16)
            if all((value ^ key_guess) in IMAGE_SET for value in observed)
        ]
        observed_by_pos.append(observed)
        candidates_by_pos.append(candidates)
        recovered_nibbles.append(candidates[0] if len(candidates) == 1 else 0)

    return join_nibbles(recovered_nibbles), candidates_by_pos, observed_by_pos


def format_hex_set(values: set[int]) -> str:
    return "{" + ", ".join(f"{value:X}" for value in sorted(values)) + "}"


def format_candidates(values: list[int]) -> str:
    return "{" + ", ".join(f"{value:X}" for value in values) + "}"


def build_ciphertext_corpus(sample_count: int = 65536) -> list[int]:
    plaintexts = list(range(65536))
    random.Random(20260515).shuffle(plaintexts)
    return [encrypt(plain) for plain in plaintexts[:sample_count]]


def demo_lines(sample_count: int = 65536) -> list[str]:
    ciphertexts = build_ciphertext_corpus(sample_count)
    recovered, candidates_by_pos, observed_by_pos = recover_last_round_key(ciphertexts)

    lines = [
        "唯密文攻击恢复最后一轮密钥",
        "--------------------------",
        f"非满射 S 盒像集 A     = {format_hex_set(IMAGE_SET)}",
        f"不可能的 S 盒输出     = {format_hex_set(set(range(16)) - IMAGE_SET)}",
        f"攻击使用的密文数量    = {len(ciphertexts)}",
        f"真实最后一轮密钥      = {ROUND_KEYS[-1]:04X}",
        "",
    ]

    for pos, (observed, candidates) in enumerate(zip(observed_by_pos, candidates_by_pos), start=1):
        lines.append(
            f"第 {pos} 个半字节: 观察到的 C_i = {format_hex_set(observed):<47} "
            f"候选 = {format_candidates(candidates)}"
        )

    lines.extend(
        [
            "",
            f"恢复出的最后一轮密钥  = {recovered:04X}",
            f"攻击是否成功          = {'是' if recovered == ROUND_KEYS[-1] else '否'}",
        ]
    )
    return lines


def convergence_lines() -> list[str]:
    sizes = [16, 64, 256, 1024, 4096, 65536]
    lines = [
        "密文数量增加时，候选集合逐步收敛",
        "--------------------------------",
        "样本数  | 半字节1 半字节2 半字节3 半字节4 | 恢复结果",
    ]
    for size in sizes:
        ciphertexts = build_ciphertext_corpus(size)
        recovered, candidates_by_pos, _ = recover_last_round_key(ciphertexts)
        counts = " ".join(f"{len(candidates):7d}" for candidates in candidates_by_pos)
        recovered_text = f"{recovered:04X}" if all(len(c) == 1 for c in candidates_by_pos) else "未唯一"
        lines.append(f"{size:7d} | {counts} | {recovered_text}")
    return lines


def render_text_png(lines: list[str], output_path: Path, title: str) -> None:
    from PIL import Image, ImageDraw, ImageFont

    font_path = "/System/Library/Fonts/STHeiti Medium.ttc"
    font = ImageFont.truetype(font_path, size=20)
    title_font = ImageFont.truetype(font_path, size=24)
    margin = 28
    line_height = 28
    title_height = 44
    width = max(920, max(int(font.getlength(line)) for line in lines) + margin * 2)
    height = margin * 2 + title_height + line_height * len(lines)

    image = Image.new("RGB", (width, height), (23, 26, 33))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((12, 12, width - 12, height - 12), radius=12, outline=(84, 91, 107), width=2)
    draw.text((margin, margin), title, font=title_font, fill=(232, 238, 247))

    y = margin + title_height
    for line in lines:
        color = (176, 224, 190) if "成功" in line or "恢复出" in line else (220, 226, 235)
        draw.text((margin, y), line, font=font, fill=color)
        y += line_height

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path)


def write_images() -> None:
    image_dir = Path("images")
    render_text_png(demo_lines(), image_dir / "attack-output.png", "SPN 攻击运行结果")
    render_text_png(convergence_lines(), image_dir / "attack-convergence.png", "密文样本增长实验")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=65536)
    parser.add_argument("--make-images", action="store_true")
    args = parser.parse_args()

    if args.make_images:
        write_images()

    for line in demo_lines(args.samples):
        print(line)


if __name__ == "__main__":
    main()
