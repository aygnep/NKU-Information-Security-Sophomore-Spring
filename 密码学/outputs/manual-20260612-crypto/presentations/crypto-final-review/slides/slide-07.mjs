import { C, base, footer, bulletList, callout } from "./slide_helpers.mjs";
export async function slide07(presentation, ctx) {
  const slide = presentation.slides.add();
  base(slide, ctx, "AES 必背清单");
  bulletList(slide, ctx, ["分组长度固定 128 bit；密钥 128/192/256 bit 对应 10/12/14 轮", "轮结构：SubBytes, ShiftRows, MixColumns, AddRoundKey", "S 盒：GF(2^8) 求逆 + 仿射变换；00 的逆按 00 处理", "工作模式：ECB 泄露相同分组，CBC 链接前一密文分组"], 96, 205, 930, C.teal, 24, 68);
  callout(slide, ctx, "往年题可能让你算有限域逆元或读差分表最大值。");
  footer(slide, ctx, 7);
  return slide;
}
