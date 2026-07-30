import { C, base, footer } from "./slide_helpers.mjs";
export async function slide14(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "伪代码最后 2 天清单");
  const items = ["扩展欧几里得：会表格/回代求逆", "Miller-Rabin：分解 n-1、平方链、错误概率", "AES：轮函数顺序与最后一轮无 MixColumns", "倍加-和 + NAF：为什么减少点加", "BBS：初始化、平方递推、输出位"];
  items.forEach((item, i) => {
    const x = i % 2 === 0 ? 90 : 660;
    const y = 205 + Math.floor(i / 2) * 125;
    ctx.addShape(slide, { x, y, w: 470, h: 82, fill: "#FFFFFF", line: { style: "solid", fill: "#D9DFD6", width: 1 } });
    ctx.addText(slide, { x: x + 20, y: y + 20, w: 52, h: 42, text: "□", fontSize: 30, color: C.teal, bold: true, typeface: "Aptos" });
    ctx.addText(slide, { x: x + 72, y: y + 20, w: 360, h: 45, text: item, fontSize: 21, color: C.ink, bold: true, typeface: "PingFang SC" });
  });
  footer(slide, ctx, 14);
  return slide;
}
