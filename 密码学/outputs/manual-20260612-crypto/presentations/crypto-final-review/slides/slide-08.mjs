import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide08(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "Hash 与 MAC：小题为主，定理要准");
  bulletList(slide, ctx, ["安全性质：原像困难、第二原像困难、抗碰撞", "生日攻击：找碰撞复杂度约 2^(n/2)，不是 2^n", "迭代 Hash：预处理填充保证输入编码单射", "抗碰撞压缩函数可迭代构造抗碰撞 Hash 函数"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "Hash 大题少不等于可以不看，判断/填空喜欢考结论。");
  footer(slide, ctx, 8);
  return slide;
}
