import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "先看考试信号：80 分基础 + 20 分思考题");
  bulletList(slide, ctx, ["判断题反复出现：SM2/SM3 所属体制、Z_3 上 2x2 可逆矩阵数量、扩展欧几里得复杂度、RSA 语义安全、AES 分组长度。", "填空题倾向：仿射密码密钥空间、Bayes 条件概率、伪平方数/二次剩余、简单密码体制解密。", "大题高频：LFSR 周期、置换密码求逆置换、AES 差分表分析、CRT 求二次同余、BBS 安全性、ECDSA 计算与 k 复用推导。", "伪代码要准备：Miller-Rabin、AES 加密流程、倍加-和/NAF、BBS 生成器、扩展欧几里得。"], 96, 205, 930, C.teal, 24, 68);
  
  footer(slide, ctx, 2);
  return slide;
}
