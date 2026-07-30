import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide11(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "ECC/ElGamal：把乘法群换成椭圆曲线加法群");
  bulletList(slide, ctx, ["离散对数问题：已知 A 与 kA，求 k 困难", "倍加-和：按二进制展开做点倍加和点加", "NAF：减少非零位，降低点加次数，约有 11% 效率收益", "ECElGamal：随机数 k 让密文随机化，安全性靠 ECDLP/CDH 直觉"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "椭圆曲线题常先算点阶/点加，再问体制或安全性。");
  footer(slide, ctx, 11);
  return slide;
}
