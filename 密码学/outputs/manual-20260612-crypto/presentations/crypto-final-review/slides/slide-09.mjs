import { C, base, footer } from "./slide_helpers.mjs";
export async function slide09(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "RSA：数论工具比背体制更值钱");
  const steps = ["扩展欧几里得 -> 模逆", "欧拉函数/费马定理 -> 指数化简", "CRT -> 合并同余/四个平方根", "Miller-Rabin -> 随机素性测试", "RSA -> 陷门单向函数与语义安全陷阱"];
  steps.forEach((s, i) => {
    const x = 70 + i * 225;
    ctx.addShape(slide, { x, y: 300, w: 178, h: 108, fill: i % 2 ? "#FFFFFF" : "#EEF2F5", line: { style: "solid", fill: C.blue, width: 2 } });
    ctx.addText(slide, { x: x + 16, y: 324, w: 146, h: 60, text: s, fontSize: 19, color: C.ink, bold: true, align: "center", typeface: "PingFang SC" });
    if (i < steps.length - 1) ctx.addText(slide, { x: x + 184, y: 337, w: 35, h: 40, text: "→", fontSize: 28, color: C.red, bold: true, typeface: "Aptos" });
  });
  ctx.addText(slide, { x: 90, y: 500, w: 980, h: 44, text: "大题解法往往不是背 RSA，而是把这些工具串起来。", fontSize: 26, color: C.red, bold: true, align: "center", typeface: "PingFang SC" });
  footer(slide, ctx, 9);
  return slide;
}
