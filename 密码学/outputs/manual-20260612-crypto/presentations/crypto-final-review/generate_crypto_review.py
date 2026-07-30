import json
import os
from pathlib import Path


ROOT = Path("/Users/peng/大二下/密码学")
EPA = ROOT / "期末复习" / "EPA"
WORK = ROOT / "outputs" / "manual-20260612-crypto" / "presentations" / "crypto-final-review"
SLIDES = WORK / "slides"
EXAMPASS = Path("/Users/peng/Claude-sources/ExamPass-Assistant")

COURSE_SOURCES = [
    "期末复习/ppt/Chapter1.pdf 古典密码学",
    "期末复习/ppt/Chapter2.pdf Shannon 理论",
    "期末复习/ppt/Chapter3.pdf 分组密码与 AES",
    "期末复习/ppt/Chapter4.pdf Hash 与 MAC",
    "期末复习/ppt/Chapter5.pdf RSA 与整数因子分解",
    "期末复习/ppt/Chapter6.pdf 公钥密码与离散对数/ECC",
    "期末复习/ppt/Chapter7.pdf 签名方案/ECDSA",
    "期末复习/ppt/Chapter8.pdf 伪随机数生成",
    "期末复习/exam/2021级密码学考试.pdf",
    "期末复习/exam/2022级密码学考试.pdf",
    "期末复习/exam/密码学复习修订版.pdf",
]

CHAPTERS = [
    {
        "name": "古典密码学与流密码",
        "weight": "中",
        "must": ["仿射密钥空间 312", "维吉尼亚 Kasiski/重合指数", "Hill/置换密码解密", "LFSR 周期与线性方程攻击"],
        "pitfall": "维吉尼亚不能直接按单表频率分析；LFSR 最大周期是 2^n-1，不是 2^n。",
    },
    {
        "name": "Shannon 理论",
        "weight": "中",
        "must": ["完善保密性", "Bayes/条件概率", "熵最大在均匀分布", "伪密钥与唯一解距离"],
        "pitfall": "均匀分布时熵最大，不是最小；一次一密安全但密钥管理代价极高。",
    },
    {
        "name": "分组密码、SPN、AES",
        "weight": "高",
        "must": ["SPN 线性/差分攻击套路", "AES 128-bit 分组", "AES-128/192/256 对应 10/12/14 轮", "S 盒有限域求逆"],
        "pitfall": "AES 三种密钥长度的明文分组长度都一样；差分攻击是选择明文攻击。",
    },
    {
        "name": "Hash 与消息认证",
        "weight": "中低",
        "must": ["抗碰撞压缩函数迭代构造", "生日攻击量级", "Merkle-Damgard 填充单射", "CBC-MAC 风险"],
        "pitfall": "往年说 Hash 大题少，但定理结论和碰撞概率仍适合判断/填空。",
    },
    {
        "name": "RSA 与数论工具",
        "weight": "高",
        "must": ["扩展欧几里得/模逆", "CRT", "Miller-Rabin 伪代码", "RSA 语义安全判断", "p-1 分解与防御"],
        "pitfall": "裸 RSA 不是语义安全；不要只背体制，要会算模逆、CRT 与阶。",
    },
    {
        "name": "离散对数、ECC、ElGamal",
        "weight": "高",
        "must": ["DLP/CDH/DDH 区分", "椭圆曲线加法与倍加-和", "NAF 提效", "ECElGamal 安全性表达"],
        "pitfall": "椭圆曲线题常把数论计算和体制叙述混在一起考。",
    },
    {
        "name": "签名方案与 ECDSA",
        "weight": "很高",
        "must": ["RSA/ElGamal/Schnorr/DSA/ECDSA 框架", "ECDSA 签名计算", "固定或泄露 k 推私钥", "安全性证明口径"],
        "pitfall": "ECDSA 的临时随机数 k 复用会把私钥变成线性方程可解。",
    },
    {
        "name": "PRBG 与 BBS",
        "weight": "中高",
        "must": ["PRBG/下一比特预测", "BBS 状态递推", "二次剩余与 Jacobi/Legendre", "概率加密"],
        "pitfall": "BBS 安全性和因子分解困难相关；考试喜欢配 CRT 二次同余一起考。",
    },
]

EXAM_SIGNALS = [
    "判断题反复出现：SM2/SM3 所属体制、Z_3 上 2x2 可逆矩阵数量、扩展欧几里得复杂度、RSA 语义安全、AES 分组长度。",
    "填空题倾向：仿射密码密钥空间、Bayes 条件概率、伪平方数/二次剩余、简单密码体制解密。",
    "大题高频：LFSR 周期、置换密码求逆置换、AES 差分表分析、CRT 求二次同余、BBS 安全性、ECDSA 计算与 k 复用推导。",
    "伪代码要准备：Miller-Rabin、AES 加密流程、倍加-和/NAF、BBS 生成器、扩展欧几里得。",
]

QUESTIONS = [
    {"type": "choice", "points": 4, "question": "仿射密码 e(x)=ax+b mod 26 要可逆，a 必须满足什么条件？", "options": ["a 与 26 互素", "a 是偶数", "b 与 26 互素", "a+b=26"], "answer": 0, "explanation": "乘法部分 x -> ax 必须是 Z_26 上的一一映射，因此 gcd(a,26)=1。", "pitfall": "b 只负责平移，不影响可逆性。"},
    {"type": "choice", "points": 4, "question": "关于维吉尼亚密码分析，下列说法正确的是？", "options": ["可直接按单表代换频率分析完整密文", "先估计密钥长度，再对各子串做频率分析", "密钥长度越短越接近一次一密", "Kasiski 测试一定能给出唯一密钥"], "answer": 1, "explanation": "维吉尼亚是多表代换。常见流程是 Kasiski 或重合指数估 m，再分组求各位置移位。", "pitfall": "直接对整体做单表频率分析会被多表混合抹平。"},
    {"type": "choice", "points": 4, "question": "n 级 LFSR 的最大周期通常是多少？", "options": ["2^n", "2^n-1", "n^2-1", "2n"], "answer": 1, "explanation": "全零状态会被困住，m 序列最大周期为 2^n-1。一般 FSR 可达 de Bruijn 周期 2^n。", "pitfall": "FSR 和 LFSR 的最大周期不要混。"},
    {"type": "choice", "points": 4, "question": "以下哪项最准确描述完善保密性？", "options": ["攻击者计算能力不足", "密文不泄露任何关于明文的概率信息", "密钥长度足够长即可", "算法不公开"], "answer": 1, "explanation": "完善保密性是无条件安全：P(M=m|C=c)=P(M=m)。", "pitfall": "Kerckhoffs 原则下算法公开，安全性来自密钥/分布而不是保密算法。"},
    {"type": "choice", "points": 4, "question": "AES-128、AES-192、AES-256 的明文分组长度关系是？", "options": ["128/192/256 bit", "都为 128 bit", "都为 64 bit", "随轮数改变"], "answer": 1, "explanation": "AES 固定 128 bit 分组；三种版本改变的是密钥长度和轮数：10/12/14。", "pitfall": "往年判断题常考这个。"},
    {"type": "choice", "points": 4, "question": "差分密码分析的攻击模型通常是？", "options": ["唯密文攻击", "已知密文攻击", "选择明文攻击", "选择密文攻击"], "answer": 2, "explanation": "差分分析需要构造具有特定输入差分的明文对，观察输出差分。", "pitfall": "线性分析常用已知明文，差分分析常用选择明文。"},
    {"type": "choice", "points": 4, "question": "裸 RSA 加密是否语义安全？", "options": ["是，因为基于大整数分解", "否，因为确定性加密可被区分", "是，因为公钥公开", "取决于 e 是否为 65537"], "answer": 1, "explanation": "裸 RSA 是确定性的，相同明文给相同密文，不满足语义安全；实际要加随机填充。", "pitfall": "困难问题只说明求逆难，不自动给语义安全。"},
    {"type": "choice", "points": 4, "question": "Miller-Rabin 一轮测试中，错误接受合数的概率上界常记为？", "options": ["1/2", "1/4", "1/8", "0"], "answer": 1, "explanation": "课件与复习资料中强调一轮错误概率至多 1/4，多轮独立重复指数下降。", "pitfall": "它是 Monte Carlo 素性测试，不是确定性证明。"},
    {"type": "tf", "points": 3, "question": "均匀分布时随机变量的熵最大。", "options": [], "answer": 0, "explanation": "熵度量不确定性，有限符号集上均匀分布最不确定。", "pitfall": "往年题里出现过「均匀时熵最小」这类反向说法。"},
    {"type": "tf", "points": 3, "question": "SM3 是对称加密算法。", "options": [], "answer": 1, "explanation": "SM3 是密码杂凑算法；SM4 是分组密码；SM2 属于公钥密码/椭圆曲线密码。", "pitfall": "SM2/SM3/SM4 名称相近，容易混。"},
    {"type": "tf", "points": 3, "question": "如果 ECDSA 两次签名复用了同一个临时随机数 k，则可能恢复私钥。", "options": [], "answer": 0, "explanation": "两条签名方程共享同一个 k，可先消去私钥或求出 k，再回代求私钥。", "pitfall": "ECDSA 安全性非常依赖每次签名的 k 不泄露、不复用。"},
    {"type": "tf", "points": 3, "question": "抗碰撞压缩函数经过正确迭代构造后，可得到抗碰撞 Hash 函数。", "options": [], "answer": 0, "explanation": "这是 Merkle-Damgard 类定理的核心结论之一，往年 Hash 题多考结论。", "pitfall": "填充必须消除二义性，不能随便拼接。"},
    {"type": "fill", "points": 5, "question": "仿射密码在 26 个英文字母上的密钥空间大小为 ____。", "options": [], "answer": "312", "explanation": "a 有 phi(26)=12 种，b 有 26 种，总数 12*26=312。", "pitfall": "不要写成 26*26。"},
    {"type": "fill", "points": 5, "question": "AES 的三种密钥长度 128/192/256 bit 对应轮数分别为 ____、____、____。", "options": [], "answer": [["10"], ["12"], ["14"]], "explanation": "AES-128 为 10 轮，AES-192 为 12 轮，AES-256 为 14 轮。", "pitfall": "分组长度仍固定为 128 bit。"},
    {"type": "short", "points": 8, "question": "说明 Kasiski 测试为什么能估计维吉尼亚密码的密钥长度。", "options": [], "answer": -1, "explanation": "重复明文片段若出现在相同密钥相位，会加密成重复密文片段；这些重复片段间距往往是密钥长度 m 的倍数。收集多个间距后取最大公因数或其因子，作为 m 的候选。", "pitfall": "它只能给候选长度，不能保证唯一正确。"},
    {"type": "calc", "points": 10, "question": "用扩展欧几里得算法求 17 在模 3120 下的逆元。", "options": [], "answer": -1, "explanation": "3120=17*183+9；17=9*1+8；9=8*1+1。回代：1=9-8=9-(17-9)=2*9-17=2*(3120-17*183)-17=2*3120-367*17。因此 17^{-1} mod 3120 = -367 mod 3120 = 2753。", "pitfall": "最后要取正的模代表元。"},
    {"type": "calc", "points": 10, "question": "已知 LFSR 级数 m=5，至少需要多少连续密钥流比特才能理论上确定反馈系数？最大周期是多少？", "options": [], "answer": -1, "explanation": "线性方程攻击需要约 2m 个连续比特，因此至少 10 比特；5 级 LFSR 最大周期为 2^5-1=31。", "pitfall": "往年资料里出现过周期 1 和 15 的具体作业题，核心仍是状态重复与特征多项式。"},
    {"type": "essay", "points": 12, "question": "解释为什么固定 ECDSA 的 k 会导致私钥泄露，并写出推导思路。", "options": [], "answer": -1, "explanation": "ECDSA 签名满足 s=k^{-1}(H(m)+dr) mod q。若两次签名同 k，则 r 相同，有 s1-s2=k^{-1}(H(m1)-H(m2))，可求 k=(H(m1)-H(m2))/(s1-s2) mod q；再由 d=(sk-H(m))/r mod q 求私钥。", "pitfall": "需要在模 q 下求逆；r=0 或 s=0 时签名应重选 k。"},
    {"type": "comprehensive", "points": 13, "question": "给出一个考前综合题框架：CRT 求二次同余四个根，并说明它和 BBS 安全性的联系。", "options": [], "answer": -1, "explanation": "若 n=pq 且 p,q 为奇素数，先分别在模 p、模 q 下求 x^2=a 的两个根，再用 CRT 组合成模 n 下四个根。BBS 的状态在 QR(n) 中迭代 x_{i+1}=x_i^2 mod n；从平方值反推根与分解 n 密切相关，因此安全性依赖因子分解困难。", "pitfall": "不要只会套 CRT，必须说明为什么会有四个组合根。"},
]

SLIDE_DATA = [
    {"kicker": "Cryptography Final Review", "title": "密码学期末复习总览", "subtitle": "按课件 + 往年题信号重排的考前路径", "kind": "cover"},
    {"title": "先看考试信号：80 分基础 + 20 分思考题", "bullets": EXAM_SIGNALS, "kind": "signal"},
    {"title": "复习优先级地图", "kind": "matrix"},
    {"title": "古典密码：会算、会攻、会说破绽", "bullets": ["仿射：gcd(a,26)=1，密钥空间 phi(26)*26=312", "维吉尼亚：先估密钥长度 m，再逐列频率分析", "Hill/置换：矩阵可逆、逆置换、已知明文恢复密钥", "LFSR：状态重复导致周期；2m 比特可列方程求反馈系数"], "trap": "别把密钥空间大误认为安全，统计结构才是攻击入口。"},
    {"title": "Shannon 理论：判断题最爱反着问", "bullets": ["完善保密性：P(M|C)=P(M)，密文不改变明文后验", "一次一密满足完善保密性，但密钥只能用一次", "熵：均匀分布时最大，确定事件信息量最小", "伪密钥/唯一解距离：问的是密钥含糊度随密文长度如何变化"], "trap": "「计算上难」不是「无条件安全」。"},
    {"title": "SPN 与分组密码分析：两条攻击链", "kind": "flow", "columns": [["线性分析", "找 S 盒线性逼近", "用堆积引理合成偏差", "穷举部分轮密钥，统计偏差"], ["差分分析", "构造输入异或差分", "查差分分布表，连差分链", "过滤候选密钥，验证高概率路径"]]},
    {"title": "AES 必背清单", "bullets": ["分组长度固定 128 bit；密钥 128/192/256 bit 对应 10/12/14 轮", "轮结构：SubBytes, ShiftRows, MixColumns, AddRoundKey", "S 盒：GF(2^8) 求逆 + 仿射变换；00 的逆按 00 处理", "工作模式：ECB 泄露相同分组，CBC 链接前一密文分组"], "trap": "往年题可能让你算有限域逆元或读差分表最大值。"},
    {"title": "Hash 与 MAC：小题为主，定理要准", "bullets": ["安全性质：原像困难、第二原像困难、抗碰撞", "生日攻击：找碰撞复杂度约 2^(n/2)，不是 2^n", "迭代 Hash：预处理填充保证输入编码单射", "抗碰撞压缩函数可迭代构造抗碰撞 Hash 函数"], "trap": "Hash 大题少不等于可以不看，判断/填空喜欢考结论。"},
    {"title": "RSA：数论工具比背体制更值钱", "kind": "pipeline", "steps": ["扩展欧几里得 -> 模逆", "欧拉函数/费马定理 -> 指数化简", "CRT -> 合并同余/四个平方根", "Miller-Rabin -> 随机素性测试", "RSA -> 陷门单向函数与语义安全陷阱"]},
    {"title": "Miller-Rabin 伪代码口径", "bullets": ["写 n-1=2^s*d，其中 d 为奇数", "随机取 a，计算 x=a^d mod n", "若 x=1 或 x=n-1，当前轮通过", "循环平方 x=x^2 mod n，若出现 n-1 则通过", "否则判合数；单轮错误概率至多 1/4"], "trap": "这是偏 Monte Carlo：多轮把错误概率压低，不是单轮零错误。"},
    {"title": "ECC/ElGamal：把乘法群换成椭圆曲线加法群", "bullets": ["离散对数问题：已知 A 与 kA，求 k 困难", "倍加-和：按二进制展开做点倍加和点加", "NAF：减少非零位，降低点加次数，约有 11% 效率收益", "ECElGamal：随机数 k 让密文随机化，安全性靠 ECDLP/CDH 直觉"], "trap": "椭圆曲线题常先算点阶/点加，再问体制或安全性。"},
    {"title": "签名方案：ECDSA 是今年最值得押的大题", "kind": "formula", "formula": "r = x(kA) mod q\ns = k^{-1}(H(m)+dr) mod q\nverify: u1=H(m)s^{-1}, u2=rs^{-1}", "bullets": ["随机数 k 必须每次独立且保密", "若两次复用 k，可由 s1-s2 求 k，再回代求私钥 d", "答安全性题时先说攻击模型，再说规约/困难问题"]},
    {"title": "BBS 与 PRBG：安全性题要讲清联系", "bullets": ["BBS 递推：x_{i+1}=x_i^2 mod n，n=pq 且 p,q 为 Blum 素数", "输出可取最低位或若干位；核心是下一比特不可预测", "从平方值反推根与分解 n 有关", "CRT 二次同余会产生四个平方根，是 BBS 分析的计算底座"], "trap": "BBS 不只是背名字，常和 CRT/二次剩余一起考。"},
    {"title": "伪代码最后 2 天清单", "kind": "checklist", "bullets": ["扩展欧几里得：会表格/回代求逆", "Miller-Rabin：分解 n-1、平方链、错误概率", "AES：轮函数顺序与最后一轮无 MixColumns", "倍加-和 + NAF：为什么减少点加", "BBS：初始化、平方递推、输出位"]},
    {"title": "100 分模拟卷蓝图", "kind": "blueprint"},
    {"title": "考场策略", "bullets": ["先拿判断填空：SM 系列、AES 参数、熵、RSA 语义安全、仿射密钥空间", "计算题先写算法骨架，再带入数值，错一步也保留过程分", "ECDSA/RSA/BBS 证明题先写安全依赖的困难问题，再写为什么攻击会归约过去", "复杂体制如果题面给了，不要背诵浪费时间，重点检查模逆、阶、CRT、k 是否复用"], "trap": "把会背的内容变成可评分步骤，才是期末局的关键。"},
]


def ensure_dirs():
    for path in [EPA, WORK, SLIDES, WORK / "preview", WORK / "layout", WORK / "qa"]:
        path.mkdir(parents=True, exist_ok=True)


def write_skill_notes():
    (WORK / "profile-plan.txt").write_text(
        "\n".join([
            "task mode: create",
            "primary deck-profile: engineering-platform",
            "secondary gates: appendix-heavy because the course uses formulas, algorithms, and exam blueprints.",
            "required proof objects: priority map, attack-flow comparison, RSA tool pipeline, ECDSA formula derivation, mock-exam blueprint.",
            "source requirements: local course PDFs and prior exam PDFs only; no web reference used.",
            "asset constraints: no logos or external identity assets.",
            "QA gates: editable text/shapes, readable Chinese at 16:9, no repeated card-grid cadence, includes exam signal evidence.",
            "known missing inputs: exact instructor grading rubric is not provided; blueprint inferred from local prior-exam notes.",
        ]) + "\n",
        encoding="utf-8",
    )
    (WORK / "source-notes.txt").write_text(
        "Sources used:\n" + "\n".join(f"- {src}" for src in COURSE_SOURCES) + "\n\nNo external web sources were used.\n",
        encoding="utf-8",
    )
    (WORK / "reference-audit.txt").write_text(
        "The source PDFs are lecture and review materials, not a slide design template. "
        "They were used for content scope and exam emphasis. The output deck is newly authored for revision.\n",
        encoding="utf-8",
    )
    (WORK / "contact-sheet-plan.txt").write_text(
        "\n".join([
            "1 cover with strong title rail",
            "2 exam signal evidence list",
            "3 priority heat map",
            "4-5 dense concept notes",
            "6 two-column attack flow",
            "7-8 parameter/theorem notes",
            "9 pipeline diagram",
            "10 pseudocode checklist",
            "11 ECC concept notes",
            "12 ECDSA formula slide",
            "13 PRBG/BBS notes",
            "14 checklist slide",
            "15 mock exam blueprint",
            "16 final strategy",
        ]) + "\n",
        encoding="utf-8",
    )


def html_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write_html_outputs():
    import sys
    sys.path.insert(0, str(EXAMPASS / "scripts"))
    from template_engine import save_graph_html, save_knowledge_html, save_test

    body = []
    body.append("<h2>一、考前路线图</h2>")
    body.append("<p><span class=\"kp\">复习顺序建议：ECDSA/AES/RSA/BBS 优先，其次古典密码、Shannon、Hash。</span><span class=\"exp\">这个排序来自本地课件覆盖范围和 2021/2022 级往年题信号：计算与证明题集中在分组密码、公钥密码、椭圆曲线签名和伪随机生成。</span></p>")
    body.append("<blockquote>易错：不要把「老师可能会给体制描述」理解成不用复习。体制可给，但模逆、CRT、阶、随机数 k 泄露这些计算不会替你做。</blockquote>")
    body.append("<h2>二、章节知识清单</h2>")
    for ch in CHAPTERS:
        tag = "tag-must" if ch["weight"] in ["高", "很高"] else "tag-key"
        body.append(f"<h3>{html_escape(ch['name'])} <span class=\"{tag}\">{html_escape(ch['weight'])}</span></h3>")
        body.append("<ul>" + "".join(f"<li><span class=\"kp\">{html_escape(item)}</span></li>" for item in ch["must"]) + "</ul>")
        body.append(f"<blockquote>易错：{html_escape(ch['pitfall'])}</blockquote>")
    body.append("<h2>三、伪代码与计算题模板</h2>")
    body.append("<h3>Miller-Rabin <span class=\"tag-must\">必考</span></h3>")
    body.append("<p><span class=\"kp\">先写 n-1=2^s d，其中 d 为奇数；随机取 a，检查 a^d 及连续平方是否出现 -1。</span><span class=\"exp\">若平方链从未到达 n-1，则 a 见证 n 为合数。多轮重复把错误概率按 (1/4)^t 压低。</span></p>")
    body.append("<h3>ECDSA k 复用推导 <span class=\"tag-must\">必考</span></h3>")
    body.append("<p><span class=\"kp\">s=k^{-1}(H(m)+dr) mod q。</span><span class=\"exp\">若两次签名共用 k，则 r 相同，s_1-s_2=k^{-1}(H(m_1)-H(m_2))，先求 k，再回代求 d。</span></p>")
    body.append("<h3>CRT 二次同余 <span class=\"tag-key\">重点</span></h3>")
    body.append("<p><span class=\"kp\">模 p 两根 × 模 q 两根，经 CRT 组合成模 n=pq 的四个根。</span><span class=\"exp\">BBS 安全性题常要求说明从平方值反推根与分解 n 的联系。</span></p>")
    save_knowledge_html("\n".join(body), str(EPA / "密码学期末复习知识清单.html"), "密码学期末复习知识清单")

    save_test(QUESTIONS, str(EPA / "密码学期末自测题.html"), "密码学期末自测题", "覆盖判断、填空、计算、论述；满分 100 分", duration_minutes=75)
    save_test(QUESTIONS[:8] + QUESTIONS[12:], str(EPA / "密码学期末模拟卷.html"), "密码学期末模拟卷", "按往年题型压缩：选择 + 填空 + 计算/综合；满分约 80 分", duration_minutes=90)

    tree = {
        "title": "密码学期末知识图谱",
        "nodes": [
            {
                "id": "root",
                "label": "密码学期末",
                "type": "root",
                "importance": "must",
                "children": [
                    {"id": f"c{i}", "label": ch["name"], "type": "chapter", "importance": ch["weight"], "children": [
                        {"id": f"c{i}-{j}", "label": item, "type": "concept", "importance": "must" if ch["weight"] in ["高", "很高"] else "key"}
                        for j, item in enumerate(ch["must"])
                    ]}
                    for i, ch in enumerate(CHAPTERS, 1)
                ],
            }
        ],
    }
    save_graph_html(tree, str(EPA / "密码学期末知识图谱.html"), tree["title"])


def write_markdown():
    lines = ["# 密码学期末复习速查", "", "## 最高优先级", ""]
    for ch in CHAPTERS:
        lines.append(f"### {ch['name']}（权重：{ch['weight']}）")
        for item in ch["must"]:
            lines.append(f"- {item}")
        lines.append(f"- 易错：{ch['pitfall']}")
        lines.append("")
    lines.extend([
        "## 往年题信号",
        "",
        *[f"- {s}" for s in EXAM_SIGNALS],
        "",
        "## 伪代码清单",
        "",
        "- Miller-Rabin：分解 n-1、随机底数、平方链、错误概率。",
        "- 扩展欧几里得：表格法或回代法求模逆。",
        "- AES：SubBytes、ShiftRows、MixColumns、AddRoundKey；最后一轮无 MixColumns。",
        "- BBS：x_{i+1}=x_i^2 mod n，输出位与二次剩余/因子分解困难关联。",
        "- ECDSA：签名、验证、k 复用推私钥。",
        "",
    ])
    (EPA / "密码学期末复习速查.md").write_text("\n".join(lines), encoding="utf-8")


def write_slide_helper():
    helper = r'''
const C = {
  bg: "#F7F8F3",
  ink: "#132238",
  muted: "#5D6875",
  line: "#D5D9D2",
  red: "#B4473C",
  teal: "#2F7D75",
  blue: "#416C9B",
  gold: "#C79638",
  green: "#4D7C59",
  white: "#FFFFFF",
};

export function base(slide, ctx, title, kicker = "密码学期末复习") {
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: C.bg });
  ctx.addShape(slide, { x: 0, y: 0, w: 18, h: ctx.H, fill: C.ink });
  ctx.addText(slide, { x: 54, y: 34, w: 520, h: 28, text: kicker, fontSize: 18, color: C.red, bold: true, typeface: "PingFang SC" });
  if (title) ctx.addText(slide, { x: 54, y: 70, w: 900, h: 62, text: title, fontSize: 35, color: C.ink, bold: true, typeface: "PingFang SC" });
  ctx.addShape(slide, { x: 54, y: 145, w: 1120, h: 2, fill: C.line });
}

export function footer(slide, ctx, n) {
  ctx.addText(slide, { x: 1070, y: 668, w: 120, h: 26, text: String(n).padStart(2, "0"), fontSize: 16, color: C.muted, bold: true, align: "right", typeface: "Aptos" });
}

export function bulletList(slide, ctx, bullets, x, y, w, color = C.ink, size = 24, gap = 56) {
  bullets.forEach((b, i) => {
    const yy = y + i * gap;
    ctx.addShape(slide, { x, y: yy + 9, w: 9, h: 9, fill: color });
    ctx.addText(slide, { x: x + 26, y: yy, w, h: gap - 4, text: b, fontSize: size, color: C.ink, typeface: "PingFang SC", insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  });
}

export function callout(slide, ctx, text, x = 760, y = 520, w = 390, h = 86) {
  ctx.addShape(slide, { x, y, w, h, fill: "#FFF1EC", line: { style: "solid", fill: "#E3B0A8", width: 1 } });
  ctx.addText(slide, { x: x + 18, y: y + 15, w: w - 36, h: h - 20, text, fontSize: 18, color: C.red, bold: true, typeface: "PingFang SC" });
}

export function pill(slide, ctx, text, x, y, w, fill, color = C.white) {
  ctx.addShape(slide, { x, y, w, h: 34, fill, line: { style: "solid", fill, width: 0 } });
  ctx.addText(slide, { x: x + 10, y: y + 6, w: w - 20, h: 24, text, fontSize: 15, color, bold: true, align: "center", typeface: "PingFang SC" });
}

export { C };
'''
    (SLIDES / "slide_helpers.mjs").write_text(helper.strip() + "\n", encoding="utf-8")


def js_string(value):
    return json.dumps(value, ensure_ascii=False)


def write_slide_modules():
    write_slide_helper()
    for idx, slide in enumerate(SLIDE_DATA, 1):
        fn = f"slide{idx:02d}"
        path = SLIDES / f"slide-{idx:02d}.mjs"
        if slide.get("kind") == "cover":
            code = f'''
import {{ C, footer }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  ctx.addShape(slide, {{ x: 0, y: 0, w: ctx.W, h: ctx.H, fill: C.ink }});
  ctx.addShape(slide, {{ x: 0, y: 510, w: ctx.W, h: 210, fill: C.red }});
  ctx.addText(slide, {{ x: 72, y: 72, w: 780, h: 34, text: {js_string(slide["kicker"])}, fontSize: 20, color: "#F2D7C9", bold: true, typeface: "Aptos" }});
  ctx.addText(slide, {{ x: 72, y: 142, w: 820, h: 112, text: {js_string(slide["title"])}, fontSize: 58, color: C.white, bold: true, typeface: "PingFang SC" }});
  ctx.addText(slide, {{ x: 78, y: 287, w: 860, h: 52, text: {js_string(slide["subtitle"])}, fontSize: 25, color: "#DFE7EA", typeface: "PingFang SC" }});
  ctx.addText(slide, {{ x: 80, y: 560, w: 760, h: 38, text: "ExamPass Assistant extraction + local prior exams", fontSize: 23, color: C.white, bold: true, typeface: "Aptos" }});
  ctx.addText(slide, {{ x: 80, y: 612, w: 940, h: 34, text: "重点：AES / RSA / ECDSA / BBS / 伪代码 / 数论计算", fontSize: 22, color: "#FFF2DE", typeface: "PingFang SC" }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "matrix":
            code = f'''
import {{ C, base, footer, pill }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  const rows = {js_string([[c["name"], c["weight"], " / ".join(c["must"][:2])] for c in CHAPTERS])};
  const colors = {{ "很高": C.red, "高": C.gold, "中高": C.teal, "中": C.blue, "中低": C.green }};
  ctx.addText(slide, {{ x: 70, y: 172, w: 260, h: 28, text: "章节", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" }});
  ctx.addText(slide, {{ x: 430, y: 172, w: 130, h: 28, text: "权重", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" }});
  ctx.addText(slide, {{ x: 590, y: 172, w: 520, h: 28, text: "先抓的两个点", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" }});
  rows.forEach((r, i) => {{
    const y = 214 + i * 52;
    ctx.addShape(slide, {{ x: 54, y: y - 8, w: 1120, h: 50, fill: i % 2 ? "#FFFFFF" : "#EEF2EE", line: {{ style: "solid", fill: "#E0E5DE", width: 1 }} }});
    ctx.addText(slide, {{ x: 72, y, w: 330, h: 30, text: r[0], fontSize: 20, color: C.ink, bold: true, typeface: "PingFang SC" }});
    pill(slide, ctx, r[1], 430, y - 2, 86, colors[r[1]] || C.blue);
    ctx.addText(slide, {{ x: 590, y, w: 540, h: 30, text: r[2], fontSize: 18, color: C.ink, typeface: "PingFang SC" }});
  }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "flow":
            code = f'''
import {{ C, base, footer }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  const cols = {js_string(slide["columns"])};
  cols.forEach((col, i) => {{
    const x = i === 0 ? 90 : 690;
    const color = i === 0 ? C.blue : C.red;
    ctx.addText(slide, {{ x, y: 180, w: 360, h: 44, text: col[0], fontSize: 30, color, bold: true, typeface: "PingFang SC" }});
    col.slice(1).forEach((step, j) => {{
      const y = 260 + j * 100;
      ctx.addShape(slide, {{ x, y, w: 410, h: 58, fill: "#FFFFFF", line: {{ style: "solid", fill: color, width: 2 }} }});
      ctx.addText(slide, {{ x: x + 24, y: y + 14, w: 360, h: 34, text: `${{j + 1}}. ${{step}}`, fontSize: 21, color: C.ink, bold: true, typeface: "PingFang SC" }});
      if (j < 2) ctx.addText(slide, {{ x: x + 190, y: y + 64, w: 60, h: 28, text: "↓", fontSize: 25, color, bold: true, align: "center", typeface: "Aptos" }});
    }});
  }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "pipeline":
            code = f'''
import {{ C, base, footer }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  const steps = {js_string(slide["steps"])};
  steps.forEach((s, i) => {{
    const x = 70 + i * 225;
    ctx.addShape(slide, {{ x, y: 300, w: 178, h: 108, fill: i % 2 ? "#FFFFFF" : "#EEF2F5", line: {{ style: "solid", fill: C.blue, width: 2 }} }});
    ctx.addText(slide, {{ x: x + 16, y: 324, w: 146, h: 60, text: s, fontSize: 19, color: C.ink, bold: true, align: "center", typeface: "PingFang SC" }});
    if (i < steps.length - 1) ctx.addText(slide, {{ x: x + 184, y: 337, w: 35, h: 40, text: "→", fontSize: 28, color: C.red, bold: true, typeface: "Aptos" }});
  }});
  ctx.addText(slide, {{ x: 90, y: 500, w: 980, h: 44, text: "大题解法往往不是背 RSA，而是把这些工具串起来。", fontSize: 26, color: C.red, bold: true, align: "center", typeface: "PingFang SC" }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "formula":
            code = f'''
import {{ C, base, footer, bulletList }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  ctx.addShape(slide, {{ x: 78, y: 185, w: 540, h: 300, fill: C.ink }});
  ctx.addText(slide, {{ x: 112, y: 225, w: 470, h: 220, text: {js_string(slide["formula"])}, fontSize: 29, color: C.white, bold: true, typeface: "Aptos Mono" }});
  bulletList(slide, ctx, {js_string(slide["bullets"])}, 700, 210, 430, C.red, 23, 76);
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "checklist":
            code = f'''
import {{ C, base, footer }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  const items = {js_string(slide["bullets"])};
  items.forEach((item, i) => {{
    const x = i % 2 === 0 ? 90 : 660;
    const y = 205 + Math.floor(i / 2) * 125;
    ctx.addShape(slide, {{ x, y, w: 470, h: 82, fill: "#FFFFFF", line: {{ style: "solid", fill: "#D9DFD6", width: 1 }} }});
    ctx.addText(slide, {{ x: x + 20, y: y + 20, w: 52, h: 42, text: "□", fontSize: 30, color: C.teal, bold: true, typeface: "Aptos" }});
    ctx.addText(slide, {{ x: x + 72, y: y + 20, w: 360, h: 45, text: item, fontSize: 21, color: C.ink, bold: true, typeface: "PingFang SC" }});
  }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        elif slide.get("kind") == "blueprint":
            code = f'''
import {{ C, base, footer }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  const rows = [["判断题", "20", "SM/AES/熵/RSA 语义安全"], ["填空题", "15", "仿射空间、Bayes、轮数、二次剩余"], ["计算题", "25", "扩欧、CRT、LFSR、有限域"], ["简答题", "20", "维吉尼亚、Hash、Miller-Rabin"], ["综合题", "20", "ECDSA k 复用 / BBS 安全性"]];
  rows.forEach((r, i) => {{
    const y = 205 + i * 78;
    ctx.addShape(slide, {{ x: 86, y, w: 1000, h: 58, fill: i % 2 ? "#FFFFFF" : "#EEF2EE", line: {{ style: "solid", fill: "#D5D9D2", width: 1 }} }});
    ctx.addText(slide, {{ x: 112, y: y + 13, w: 190, h: 30, text: r[0], fontSize: 22, color: C.ink, bold: true, typeface: "PingFang SC" }});
    ctx.addText(slide, {{ x: 370, y: y + 13, w: 90, h: 30, text: r[1] + " 分", fontSize: 22, color: C.red, bold: true, typeface: "PingFang SC" }});
    ctx.addText(slide, {{ x: 530, y: y + 13, w: 510, h: 30, text: r[2], fontSize: 20, color: C.ink, typeface: "PingFang SC" }});
  }});
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        else:
            bullets = slide.get("bullets", [])
            trap = slide.get("trap")
            callout_code = ""
            if trap:
                if len(bullets) >= 5:
                    callout_code = f'callout(slide, ctx, {js_string(trap)}, 760, 575, 390, 70);'
                else:
                    callout_code = f'callout(slide, ctx, {js_string(trap)});'
            code = f'''
import {{ C, base, footer, bulletList, callout }} from "./slide_helpers.mjs";
export async function {fn}(presentation, ctx) {{
  const slide = presentation.slides.add();
  base(slide, ctx, {js_string(slide["title"])});
  bulletList(slide, ctx, {js_string(bullets)}, 96, 205, 930, C.teal, 24, 68);
  {callout_code}
  footer(slide, ctx, {idx});
  return slide;
}}
'''
        path.write_text(code.strip() + "\n", encoding="utf-8")


def main():
    ensure_dirs()
    write_skill_notes()
    write_html_outputs()
    write_markdown()
    write_slide_modules()


if __name__ == "__main__":
    main()
