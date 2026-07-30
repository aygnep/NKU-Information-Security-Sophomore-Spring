import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide10(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "Miller-Rabin 伪代码口径");
  bulletList(slide, ctx, ["写 n-1=2^s*d，其中 d 为奇数", "随机取 a，计算 x=a^d mod n", "若 x=1 或 x=n-1，当前轮通过", "循环平方 x=x^2 mod n，若出现 n-1 则通过", "否则判合数；单轮错误概率至多 1/4"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "这是偏 Monte Carlo：多轮把错误概率压低，不是单轮零错误。", 760, 575, 390, 70);
  footer(slide, ctx, 10);
  return slide;
}
