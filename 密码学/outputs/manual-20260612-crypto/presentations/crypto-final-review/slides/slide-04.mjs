import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide04(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "古典密码：会算、会攻、会说破绽");
  bulletList(slide, ctx, ["仿射：gcd(a,26)=1，密钥空间 phi(26)*26=312", "维吉尼亚：先估密钥长度 m，再逐列频率分析", "Hill/置换：矩阵可逆、逆置换、已知明文恢复密钥", "LFSR：状态重复导致周期；2m 比特可列方程求反馈系数"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "别把密钥空间大误认为安全，统计结构才是攻击入口。");
  footer(slide, ctx, 4);
  return slide;
}
