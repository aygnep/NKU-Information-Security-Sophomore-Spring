import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide05(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "Shannon 理论：判断题最爱反着问");
  bulletList(slide, ctx, ["完善保密性：P(M|C)=P(M)，密文不改变明文后验", "一次一密满足完善保密性，但密钥只能用一次", "熵：均匀分布时最大，确定事件信息量最小", "伪密钥/唯一解距离：问的是密钥含糊度随密文长度如何变化"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "「计算上难」不是「无条件安全」。");
  footer(slide, ctx, 5);
  return slide;
}
