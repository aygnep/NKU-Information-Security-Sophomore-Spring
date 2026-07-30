import { C, base, footer } from "./slide_helpers.mjs";
export async function slide15(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "100 分模拟卷蓝图");
  const rows = [["判断题", "20", "SM/AES/熵/RSA 语义安全"], ["填空题", "15", "仿射空间、Bayes、轮数、二次剩余"], ["计算题", "25", "扩欧、CRT、LFSR、有限域"], ["简答题", "20", "维吉尼亚、Hash、Miller-Rabin"], ["综合题", "20", "ECDSA k 复用 / BBS 安全性"]];
  rows.forEach((r, i) => {
    const y = 205 + i * 78;
    ctx.addShape(slide, { x: 86, y, w: 1000, h: 58, fill: i % 2 ? "#FFFFFF" : "#EEF2EE", line: { style: "solid", fill: "#D5D9D2", width: 1 } });
    ctx.addText(slide, { x: 112, y: y + 13, w: 190, h: 30, text: r[0], fontSize: 22, color: C.ink, bold: true, typeface: "PingFang SC" });
    ctx.addText(slide, { x: 370, y: y + 13, w: 90, h: 30, text: r[1] + " 分", fontSize: 22, color: C.red, bold: true, typeface: "PingFang SC" });
    ctx.addText(slide, { x: 530, y: y + 13, w: 510, h: 30, text: r[2], fontSize: 20, color: C.ink, typeface: "PingFang SC" });
  });
  footer(slide, ctx, 15);
  return slide;
}
