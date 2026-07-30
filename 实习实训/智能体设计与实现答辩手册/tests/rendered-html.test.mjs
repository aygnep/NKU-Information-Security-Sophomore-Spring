import assert from "node:assert/strict";
import { access, readFile } from "node:fs/promises";
import test from "node:test";

async function render() {
  const workerUrl = new URL("../dist/server/index.js", import.meta.url);
  workerUrl.searchParams.set("test", `${process.pid}-${Date.now()}`);
  const { default: worker } = await import(workerUrl.href);

  return worker.fetch(
    new Request("http://localhost/", {
      headers: { accept: "text/html" },
    }),
    {
      ASSETS: {
        fetch: async () => new Response("Not found", { status: 404 }),
      },
    },
    {
      waitUntil() {},
      passThroughOnException() {},
    },
  );
}

test("server-renders the complete Chinese defense handbook", async () => {
  const response = await render();
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type") ?? "", /^text\/html\b/i);

  const html = await response.text();
  assert.match(html, /<html lang="zh-CN">/i);
  assert.match(html, /<title>智能体设计与实现 · 小白答辩手册<\/title>/i);
  assert.match(html, /不懂 DeepAgents/);
  assert.match(html, /如果只给 30 秒，就说这一段/);
  assert.match(html, /10 页逐页讲稿/);
  assert.match(html, /严格按这个顺序操作/);
  assert.match(html, /老师高频追问/);
  assert.match(html, /满足项、加分项与风险点/);
  assert.match(html, /http:\/\/127\.0\.0\.1:8765/);

  const slideSections = [...html.matchAll(/\bdata-slide="[0-9]+"/g)];
  assert.equal(slideSections.length, 10);
  assert.match(html, /\/slides\/01_cover\.svg/);
  assert.match(html, /\/slides\/10_closing\.svg/);
  assert.match(html, /\/references\/智能体设计与实现手册\.md/);
  assert.doesNotMatch(html, /Your site is taking shape|Building your site/);
});

test("keeps the handbook content, interactions, and local evidence wired", async () => {
  const [page, layout, css, readme, launcher, staticServer] = await Promise.all([
    readFile(new URL("../app/page.tsx", import.meta.url), "utf8"),
    readFile(new URL("../app/layout.tsx", import.meta.url), "utf8"),
    readFile(new URL("../app/globals.css", import.meta.url), "utf8"),
    readFile(new URL("../README.md", import.meta.url), "utf8"),
    readFile(new URL("../打开答辩手册.command", import.meta.url), "utf8"),
    readFile(new URL("../serve_handbook.py", import.meta.url), "utf8"),
  ]);

  assert.match(page, /^"use client";/);
  assert.match(page, /const slides: SlideGuide\[\]/);
  assert.match(page, /const faqs: Faq\[\]/);
  assert.match(page, /setInterval/);
  assert.match(page, /type="search"/);
  assert.match(page, /window\.print/);
  assert.match(page, /mock 模式算不算真实 DeepAgents/);
  assert.match(page, /LangSmith 是必需的吗/);
  assert.match(page, /异步\/并行子智能体/);
  assert.match(layout, /lang="zh-CN"/);
  assert.match(layout, /favicon\.svg/);
  assert.match(css, /@media \(max-width: 620px\)/);
  assert.match(css, /@media print/);
  assert.match(readme, /19 个老师可能追问的问题/);
  assert.match(launcher, /HANDBOOK_PORT="4174"/);
  assert.match(launcher, /serve_handbook\.py/);
  assert.doesNotMatch(launcher, /python3 -m http\.server/);
  assert.match(staticServer, /parts\.path == "\/\.rsc"/);
  assert.match(staticServer, /"\/index\.rsc"/);
  assert.match(staticServer, /parts\.path\.endswith\("\/\.rsc"\)/);
  assert.match(staticServer, /def do_GET/);
  assert.match(staticServer, /def do_HEAD/);

  await Promise.all([
    access(new URL("../public/slides/01_cover.svg", import.meta.url)),
    access(new URL("../public/slides/10_closing.svg", import.meta.url)),
    access(new URL("../public/references/实验说明.md", import.meta.url)),
    access(new URL("../dist/server/index.js", import.meta.url)),
    access(new URL("../dist/client/index.html", import.meta.url)),
    access(new URL("../dist/client/index.rsc", import.meta.url)),
  ]);
});
