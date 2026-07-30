import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "智能体设计与实现 · 小白答辩手册",
  description: "结合 10 页 PPT、项目源码与实训手册整理的中文答辩讲义。",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
