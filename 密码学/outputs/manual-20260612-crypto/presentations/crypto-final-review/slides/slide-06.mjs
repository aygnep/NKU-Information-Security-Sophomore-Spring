import { C, base, footer } from "./slide_helpers.mjs";
export async function slide06(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "SPN 与分组密码分析：两条攻击链");
  const cols = [["线性分析", "找 S 盒线性逼近", "用堆积引理合成偏差", "穷举部分轮密钥，统计偏差"], ["差分分析", "构造输入异或差分", "查差分分布表，连差分链", "过滤候选密钥，验证高概率路径"]];
  cols.forEach((col, i) => {
    const x = i === 0 ? 90 : 690;
    const color = i === 0 ? C.blue : C.red;
    ctx.addText(slide, { x, y: 180, w: 360, h: 44, text: col[0], fontSize: 30, color, bold: true, typeface: "PingFang SC" });
    col.slice(1).forEach((step, j) => {
      const y = 260 + j * 100;
      ctx.addShape(slide, { x, y, w: 410, h: 58, fill: "#FFFFFF", line: { style: "solid", fill: color, width: 2 } });
      ctx.addText(slide, { x: x + 24, y: y + 14, w: 360, h: 34, text: `${j + 1}. ${step}`, fontSize: 21, color: C.ink, bold: true, typeface: "PingFang SC" });
      if (j < 2) ctx.addText(slide, { x: x + 190, y: y + 64, w: 60, h: 28, text: "↓", fontSize: 25, color, bold: true, align: "center", typeface: "Aptos" });
    });
  });
  footer(slide, ctx, 6);
  return slide;
}
