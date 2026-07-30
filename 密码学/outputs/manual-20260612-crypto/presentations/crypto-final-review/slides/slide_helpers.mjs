const C = {
  bg: "#F7F8F3",
  ink: "#132238",
  muted: "#5D6875",
  line: "#D5D9D2",
  red: "#B4473C",
  teal: "#2F7D75",
  blue: "#416C9B",
  gold: "#C79638",
  green: "#4D7C59",
  white: "#FFFFFF",
};

export function base(slide, ctx, title, kicker = "密码学期末复习") {
  ctx.addShape(slide, { x: 0, y: 0, w: ctx.W, h: ctx.H, fill: C.bg });
  ctx.addShape(slide, { x: 0, y: 0, w: 18, h: ctx.H, fill: C.ink });
  ctx.addText(slide, { x: 54, y: 34, w: 520, h: 28, text: kicker, fontSize: 18, color: C.red, bold: true, typeface: "PingFang SC" });
  if (title) ctx.addText(slide, { x: 54, y: 70, w: 900, h: 62, text: title, fontSize: 35, color: C.ink, bold: true, typeface: "PingFang SC" });
  ctx.addShape(slide, { x: 54, y: 145, w: 1120, h: 2, fill: C.line });
}

export function footer(slide, ctx, n) {
  ctx.addText(slide, { x: 1070, y: 668, w: 120, h: 26, text: String(n).padStart(2, "0"), fontSize: 16, color: C.muted, bold: true, align: "right", typeface: "Aptos" });
}

export function bulletList(slide, ctx, bullets, x, y, w, color = C.ink, size = 24, gap = 56) {
  bullets.forEach((b, i) => {
    const yy = y + i * gap;
    ctx.addShape(slide, { x, y: yy + 9, w: 9, h: 9, fill: color });
    ctx.addText(slide, { x: x + 26, y: yy, w, h: gap - 4, text: b, fontSize: size, color: C.ink, typeface: "PingFang SC", insets: { left: 0, right: 0, top: 0, bottom: 0 } });
  });
}

export function callout(slide, ctx, text, x = 760, y = 520, w = 390, h = 86) {
  ctx.addShape(slide, { x, y, w, h, fill: "#FFF1EC", line: { style: "solid", fill: "#E3B0A8", width: 1 } });
  ctx.addText(slide, { x: x + 18, y: y + 15, w: w - 36, h: h - 20, text, fontSize: 18, color: C.red, bold: true, typeface: "PingFang SC" });
}

export function pill(slide, ctx, text, x, y, w, fill, color = C.white) {
  ctx.addShape(slide, { x, y, w, h: 34, fill, line: { style: "solid", fill, width: 0 } });
  ctx.addText(slide, { x: x + 10, y: y + 6, w: w - 20, h: 24, text, fontSize: 15, color, bold: true, align: "center", typeface: "PingFang SC" });
}

export { C };
