import { C, base, footer, pill } from "./slide_helpers.mjs";
export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "复习优先级地图");
  const rows = [["古典密码学与流密码", "中", "仿射密钥空间 312 / 维吉尼亚 Kasiski/重合指数"], ["Shannon 理论", "中", "完善保密性 / Bayes/条件概率"], ["分组密码、SPN、AES", "高", "SPN 线性/差分攻击套路 / AES 128-bit 分组"], ["Hash 与消息认证", "中低", "抗碰撞压缩函数迭代构造 / 生日攻击量级"], ["RSA 与数论工具", "高", "扩展欧几里得/模逆 / CRT"], ["离散对数、ECC、ElGamal", "高", "DLP/CDH/DDH 区分 / 椭圆曲线加法与倍加-和"], ["签名方案与 ECDSA", "很高", "RSA/ElGamal/Schnorr/DSA/ECDSA 框架 / ECDSA 签名计算"], ["PRBG 与 BBS", "中高", "PRBG/下一比特预测 / BBS 状态递推"]];
  const colors = { "很高": C.red, "高": C.gold, "中高": C.teal, "中": C.blue, "中低": C.green };
  ctx.addText(slide, { x: 70, y: 172, w: 260, h: 28, text: "章节", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" });
  ctx.addText(slide, { x: 430, y: 172, w: 130, h: 28, text: "权重", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" });
  ctx.addText(slide, { x: 590, y: 172, w: 520, h: 28, text: "先抓的两个点", fontSize: 18, bold: true, color: C.muted, typeface: "PingFang SC" });
  rows.forEach((r, i) => {
    const y = 214 + i * 52;
    ctx.addShape(slide, { x: 54, y: y - 8, w: 1120, h: 50, fill: i % 2 ? "#FFFFFF" : "#EEF2EE", line: { style: "solid", fill: "#E0E5DE", width: 1 } });
    ctx.addText(slide, { x: 72, y, w: 330, h: 30, text: r[0], fontSize: 20, color: C.ink, bold: true, typeface: "PingFang SC" });
    pill(slide, ctx, r[1], 430, y - 2, 86, colors[r[1]] || C.blue);
    ctx.addText(slide, { x: 590, y, w: 540, h: 30, text: r[2], fontSize: 18, color: C.ink, typeface: "PingFang SC" });
  });
  footer(slide, ctx, 3);
  return slide;
}
