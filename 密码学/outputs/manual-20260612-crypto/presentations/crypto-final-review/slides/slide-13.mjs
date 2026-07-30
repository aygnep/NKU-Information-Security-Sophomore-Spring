import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide13(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "BBS 与 PRBG：安全性题要讲清联系");
  bulletList(slide, ctx, ["BBS 递推：x_{i+1}=x_i^2 mod n，n=pq 且 p,q 为 Blum 素数", "输出可取最低位或若干位；核心是下一比特不可预测", "从平方值反推根与分解 n 有关", "CRT 二次同余会产生四个平方根，是 BBS 分析的计算底座"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "BBS 不只是背名字，常和 CRT/二次剩余一起考。");
  footer(slide, ctx, 13);
  return slide;
}
