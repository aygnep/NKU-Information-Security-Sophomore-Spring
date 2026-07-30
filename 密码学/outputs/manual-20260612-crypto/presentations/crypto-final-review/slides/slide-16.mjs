import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide16(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "考场策略");
  bulletList(slide, ctx, ["先拿判断填空：SM 系列、AES 参数、熵、RSA 语义安全、仿射密钥空间", "计算题先写算法骨架，再带入数值，错一步也保留过程分", "ECDSA/RSA/BBS 证明题先写安全依赖的困难问题，再写为什么攻击会归约过去", "复杂体制如果题面给了，不要背诵浪费时间，重点检查模逆、阶、CRT、k 是否复用"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "把会背的内容变成可评分步骤，才是期末局的关键。");
  footer(slide, ctx, 16);
  return slide;
}
