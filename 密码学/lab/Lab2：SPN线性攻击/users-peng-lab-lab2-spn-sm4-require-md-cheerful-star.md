# Plan: SPN Linear Cryptanalysis Implementation

## Context
密码学作业要求用线性密码分析（Linear Cryptanalysis）破解 SPN 分组密码，恢复第5轮轮密钥（K5）。参考资料已有完整的学长实现，需要新建独立文件夹，写出自己的实现，要求至少能分析出第5轮密钥（K5，16位）。

## SPN 密码参数（与参考实现一致）

- 块大小：16 bit，密钥：32 bit → 5个16位轮密钥
- S盒（4→4 bit）：`[14,4,13,1,2,15,11,8,3,10,6,12,5,9,0,7]`
- P盒（位置换，0-indexed）：`[0,4,8,12,1,5,9,13,2,6,10,14,3,7,11,15]`
  - 含义：输入第i位 → 输出第P[i]位
- 密钥扩展：32位主密钥K，轮密钥为连续16位窗口，每次右移4位
  - K1=K[0:16], K2=K[4:20], K3=K[8:24], K4=K[12:28], K5=K[16:32]
- 加密流程：前3轮 XOR Ki → S盒 → P盒；第4轮 XOR K4 → S盒 → XOR K5

## 线性特征（来自 resource.md 教程，1-indexed 比特）

使用3轮线性路径，目标 S42（第4轮第2个S盒）和 S44（第4轮第4个S盒）：

- S12 线性逼近：X1⊕X3⊕X4 = Y2，偏差 +1/4（12/16次成立）
- S22 线性逼近：X2 = Y2⊕Y4，偏差 -1/4（4/16次成立）
- S32, S34 线性逼近：X2 = Y2⊕Y4，偏差 -1/4

最终3轮线性特征（等式5）：
```
U4,6 ⊕ U4,8 ⊕ U4,14 ⊕ U4,16 ⊕ P5 ⊕ P7 ⊕ P8 = ΣK（0或1）
```
其中 U4,j 是第4轮S盒的输入比特，ΣK 是固定的密钥比特异或。

攻击目标：K5 的第5-8位（nibble 2）和第13-16位（nibble 4），共256种候选。

## 文件结构

```
Lab2：SPN线性攻击&SM4差分攻击/
└── my_work/
    ├── spn.py              # SPN 加密实现（纯Python）
    ├── generate_pairs.py   # 生成8000对明密文，写入 data/pairs.txt
    ├── build_lat.py        # 构造线性逼近表（LAT），打印并验证
    ├── attack.py           # 线性密码分析攻击，恢复完整K5
    └── data/
        └── pairs.txt       # 生成的明密文对（每对两行16位二进制字符串）
```

## 各模块设计

### spn.py
- `SBOX`, `PBOX`, `SBOX_INV` 常量
- `get_round_keys(master_key: int) -> list[int]`：从32位主密钥提取5个16位轮密钥
- `encrypt(plaintext: int, master_key: int) -> int`：完整SPN加密

### generate_pairs.py
- 固定主密钥（与参考实现相同：`0b00111010100101001101011000111111`）
- 生成8000个随机16位明文，加密，写入 `data/pairs.txt`
- 格式：每对两行，16位二进制字符串（如 `0110101011001010`）

### build_lat.py
- 对每个 α∈[0,15], β∈[0,15]，计算 `LAT[α][β] = #{x: parity(x&α) == parity(S[x]&β)} - 8`
- 打印16×16表格，验证 (α=6, β=11) → LAT=+4（即 X2⊕X3=Y1⊕Y3⊕Y4，偏差1/4）

### attack.py（核心）

**Phase 1：恢复 K5 nibble 2 和 nibble 4（共8位）**

```
for k5_n2 in range(16):
  for k5_n4 in range(16):
    count = 0
    for (P, C) in pairs:
      u4_n2 = SBOX_INV[C_nibble2 ^ k5_n2]
      u4_n4 = SBOX_INV[C_nibble4 ^ k5_n4]
      # 提取 U4,6 U4,8 U4,14 U4,16（1-indexed → 0-indexed）
      z = P_bit4 ^ P_bit6 ^ P_bit7 ^ U4_5 ^ U4_7 ^ U4_13 ^ U4_15
      if z == 0: count += 1
    bias[k5_n2][k5_n4] = abs(count - 4000)
# 取 bias 最大的候选
```

**Phase 2：恢复 K5 nibble 1 和 nibble 3（共8位）**

固定 Phase 1 结果，使用两条额外线性方程（来自参考 Linear_Attack.py）：
- `x[1]⊕x[2]⊕x[4] ⊕ u[1]⊕u[5]⊕u[9]⊕u[13] = 0`
- `x[9]⊕x[10]⊕x[12] ⊕ u[3]⊕u[7]⊕u[11]⊕u[15] = 0`

遍历 nibble 1 和 nibble 3 的 256 种组合，取两条方程 bias 之和最大的候选。

**输出**：完整16位 K5，以二进制和十六进制打印，并与真实密钥对比验证。

## 验证方法

1. 运行 `generate_pairs.py` 生成数据
2. 运行 `build_lat.py` 确认 LAT 正确（(6,11)=+4）
3. 运行 `attack.py`，输出应为 K5 = 主密钥第16-31位
   - 主密钥 `0b00111010100101001101011000111111`（32位）
   - K5 = bits[16:32] = `0b1101011000111111` = `0xD63F`
4. Phase 1 的最大 bias 应明显高于其他候选（理论约 8000/32 ≈ 250）
