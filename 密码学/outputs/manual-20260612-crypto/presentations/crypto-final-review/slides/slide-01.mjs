import { C, footer } from "./slide_helpers.mjs";
export async function slide01(presentation, ctx) {
  const slide = presentation.slides.add();
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: C.ink });
  ctx.addShape(slide, { x: 0, y: 510, w: ctx.W, h: 210, fill: C.red });
  ctx.addText(slide, { x: 72, y: 72, w: 780, h: 34, text: "Cryptography Final Review", fontSize: 20, color: "#F2D7C9", bold: true, typeface: "Aptos" });
  ctx.addText(slide, { x: 72, y: 142, w: 820, h: 112, text: "密码学期末复习总览", fontSize: 58, color: C.white, bold: true, typeface: "PingFang SC" });
  ctx.addText(slide, { x: 78, y: 287, w: 860, h: 52, text: "按课件 + 往年题信号重排的考前路径", fontSize: 25, color: "#DFE7EA", typeface: "PingFang SC" });
  ctx.addText(slide, { x: 80, y: 560, w: 760, h: 38, text: "ExamPass Assistant extraction + local prior exams", fontSize: 23, color: C.white, bold: true, typeface: "Aptos" });
  ctx.addText(slide, { x: 80, y: 612, w: 940, h: 34, text: "重点：AES / RSA / ECDSA / BBS / 伪代码 / 数论计算", fontSize: 22, color: "#FFF2DE", typeface: "PingFang SC" });
  footer(slide, ctx, 1);
  return slide;
}
