import { C, base, footer, bulletList } from "./slide_helpers.mjs";
export async function slide12(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "签名方案：ECDSA 是今年最值得押的大题");
  ctx.addShape(slide, { x: 78, y: 185, w: 540, h: 300, fill: C.ink });
  ctx.addText(slide, { x: 112, y: 225, w: 470, h: 220, text: "r = x(kA) mod q\ns = k^{-1}(H(m)+dr) mod q\nverify: u1=H(m)s^{-1}, u2=rs^{-1}", fontSize: 29, color: C.white, bold: true, typeface: "Aptos Mono" });
  bulletList(slide, ctx, ["随机数 k 必须每次独立且保密", "若两次复用 k，可由 s1-s2 求 k，再回代求私钥 d", "答安全性题时先说攻击模型，再说规约/困难问题"], 700, 210, 430, C.red, 23, 76);
  footer(slide, ctx, 12);
  return slide;
}
