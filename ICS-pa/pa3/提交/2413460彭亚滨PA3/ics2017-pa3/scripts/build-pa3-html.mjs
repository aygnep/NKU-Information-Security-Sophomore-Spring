import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const mdPath = resolve(root, 'docs/pa3-detailed-guide.md');
const outPath = resolve(root, 'docs/pa3-detailed-guide.html');
const markdown = readFileSync(mdPath, 'utf8');

const escapeHtml = (value) => value
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;');

const slugBase = (text) => text
  .trim()
  .toLowerCase()
  .replace(/[`*_()[\]{}<>]/g, '')
  .replace(/[^\p{L}\p{N}]+/gu, '-')
  .replace(/^-+|-+$/g, '') || 'section';

const usedSlugs = new Map();
const slugify = (text) => {
  const base = slugBase(text);
  const count = usedSlugs.get(base) || 0;
  usedSlugs.set(base, count + 1);
  return count ? `${base}-${count + 1}` : base;
};

const inline = (text) => escapeHtml(text)
  .replace(/`([^`]+)`/g, '<code>$1</code>')
  .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

const lines = markdown.split(/\r?\n/);
const toc = [];
const blocks = [];
let i = 0;
let listBuffer = [];
let paragraphBuffer = [];
let inCode = false;
let codeLang = '';
let codeBuffer = [];

const flushParagraph = () => {
  if (!paragraphBuffer.length) return;
  blocks.push(`<p>${inline(paragraphBuffer.join(' '))}</p>`);
  paragraphBuffer = [];
};

const flushList = () => {
  if (!listBuffer.length) return;
  const ordered = listBuffer[0].ordered;
  const tag = ordered ? 'ol' : 'ul';
  blocks.push(`<${tag}>${listBuffer.map((item) => `<li>${inline(item.text)}</li>`).join('')}</${tag}>`);
  listBuffer = [];
};

const flushCode = () => {
  const lang = codeLang ? ` data-lang="${escapeHtml(codeLang)}"` : '';
  blocks.push(`<div class="code-block"${lang}><button class="copy-code" type="button">复制</button><pre><code>${escapeHtml(codeBuffer.join('\n'))}</code></pre></div>`);
  codeBuffer = [];
  codeLang = '';
};

for (; i < lines.length; i += 1) {
  const raw = lines[i];
  const fence = raw.match(/^```([^`]*)$/);
  if (fence) {
    if (inCode) {
      flushCode();
      inCode = false;
    } else {
      flushParagraph();
      flushList();
      inCode = true;
      codeLang = fence[1].trim();
    }
    continue;
  }

  if (inCode) {
    codeBuffer.push(raw);
    continue;
  }

  const heading = raw.match(/^(#{1,4})\s+(.+)$/);
  if (heading) {
    flushParagraph();
    flushList();
    const level = heading[1].length;
    const text = heading[2].trim();
    const id = slugify(text);
    toc.push({ level, text, id });
    blocks.push(`<h${level} id="${id}">${inline(text)}<a class="anchor" href="#${id}" aria-label="定位到本节">#</a></h${level}>`);
    continue;
  }

  const unordered = raw.match(/^\s*[-*]\s+(.+)$/);
  const ordered = raw.match(/^\s*\d+\.\s+(.+)$/);
  if (unordered || ordered) {
    flushParagraph();
    const isOrdered = Boolean(ordered);
    if (listBuffer.length && listBuffer[0].ordered !== isOrdered) flushList();
    listBuffer.push({ ordered: isOrdered, text: (unordered || ordered)[1] });
    continue;
  }

  if (!raw.trim()) {
    flushParagraph();
    flushList();
    continue;
  }

  flushList();
  paragraphBuffer.push(raw.trim());
}
if (inCode) flushCode();
flushParagraph();
flushList();

const nav = toc
  .filter((item) => item.level <= 3)
  .map((item) => `<a class="toc-link level-${item.level}" href="#${item.id}">${escapeHtml(item.text)}</a>`)
  .join('\n');

const content = blocks.join('\n');
const chapterCount = toc.filter((item) => item.level === 2).length;
const detailCount = toc.filter((item) => item.level === 3).length;

const html = `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PA3 详解与实现手册</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f7f4;
      --paper: #fffef9;
      --paper-2: #f1f4f0;
      --ink: #1f2421;
      --muted: #68716b;
      --line: #d9ded6;
      --green: #21745a;
      --green-dark: #164c3f;
      --amber: #b36b12;
      --red: #b34038;
      --violet: #6750a4;
      --cyan: #26707a;
      --code-bg: #111814;
      --code-ink: #eef8ee;
      --shadow: 0 18px 50px rgba(31, 36, 33, 0.12);
      --radius: 8px;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans SC", "Microsoft YaHei", sans-serif;
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      color: var(--ink);
      background:
        linear-gradient(90deg, rgba(33, 116, 90, 0.08) 1px, transparent 1px),
        linear-gradient(0deg, rgba(33, 116, 90, 0.05) 1px, transparent 1px),
        var(--bg);
      background-size: 32px 32px;
      line-height: 1.75;
    }

    .progress {
      position: fixed;
      inset: 0 auto auto 0;
      height: 4px;
      width: 0;
      background: linear-gradient(90deg, var(--green), var(--amber), var(--violet));
      z-index: 20;
    }

    .layout {
      display: grid;
      grid-template-columns: 320px minmax(0, 1fr);
      min-height: 100vh;
    }

    aside {
      position: sticky;
      top: 0;
      height: 100vh;
      padding: 24px 20px;
      border-right: 1px solid var(--line);
      background: rgba(255, 254, 249, 0.92);
      backdrop-filter: blur(14px);
      overflow: auto;
    }

    .brand {
      display: grid;
      gap: 8px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--line);
    }

    .brand h1 {
      margin: 0;
      font-size: 24px;
      line-height: 1.2;
      letter-spacing: 0;
    }

    .brand p {
      margin: 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.6;
    }

    .stats {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 16px 0;
    }

    .stat {
      border: 1px solid var(--line);
      border-radius: var(--radius);
      padding: 10px;
      background: var(--paper-2);
    }

    .stat strong {
      display: block;
      font-size: 20px;
      line-height: 1.2;
    }

    .stat span {
      color: var(--muted);
      font-size: 12px;
    }

    .search {
      position: relative;
      margin: 16px 0;
    }

    .search input {
      width: 100%;
      min-height: 42px;
      border: 1px solid var(--line);
      border-radius: var(--radius);
      padding: 10px 12px 10px 38px;
      color: var(--ink);
      background: #fff;
      font: inherit;
      outline: none;
    }

    .search input:focus {
      border-color: var(--green);
      box-shadow: 0 0 0 3px rgba(33, 116, 90, 0.14);
    }

    .search svg {
      position: absolute;
      left: 12px;
      top: 12px;
      width: 18px;
      height: 18px;
      color: var(--muted);
    }

    .toolbar {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-bottom: 16px;
    }

    button {
      border: 1px solid var(--line);
      border-radius: var(--radius);
      min-height: 38px;
      padding: 8px 10px;
      color: var(--ink);
      background: #fff;
      font: inherit;
      cursor: pointer;
    }

    button:hover { border-color: var(--green); }

    nav {
      display: grid;
      gap: 2px;
    }

    .toc-link {
      display: block;
      border-radius: 6px;
      padding: 7px 8px;
      color: var(--muted);
      text-decoration: none;
      font-size: 13px;
      line-height: 1.35;
    }

    .toc-link:hover,
    .toc-link.active {
      color: var(--green-dark);
      background: rgba(33, 116, 90, 0.1);
    }

    .toc-link.level-1 { font-weight: 750; color: var(--ink); }
    .toc-link.level-2 { padding-left: 12px; font-weight: 680; }
    .toc-link.level-3 { padding-left: 26px; }

    main {
      max-width: 1180px;
      width: 100%;
      margin: 0 auto;
      padding: 34px 42px 96px;
    }

    .reader-shell {
      background: rgba(255, 254, 249, 0.94);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow: hidden;
    }

    .intro {
      padding: 34px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(135deg, #fffef9 0%, #edf4ee 60%, #fbf0de 100%);
    }

    .intro h2 {
      margin: 0 0 12px;
      font-size: 34px;
      line-height: 1.15;
      letter-spacing: 0;
    }

    .intro p {
      max-width: 820px;
      margin: 0;
      color: #3d4841;
      font-size: 16px;
    }

    .interactive {
      display: grid;
      grid-template-columns: minmax(0, 1.2fr) minmax(280px, 0.8fr);
      gap: 16px;
      padding: 20px 34px 34px;
      border-bottom: 1px solid var(--line);
      background: #fbfbf6;
    }

    .panel {
      border: 1px solid var(--line);
      border-radius: var(--radius);
      background: #fff;
      overflow: hidden;
    }

    .panel header {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      background: var(--paper-2);
    }

    .panel header h3 {
      margin: 0;
      font-size: 15px;
      line-height: 1.25;
    }

    .panel-body { padding: 16px; }

    .flow {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 8px;
    }

    .flow button {
      display: grid;
      align-content: center;
      gap: 4px;
      min-height: 76px;
      text-align: left;
      border-color: #cfd8d1;
      background: #fdfdf9;
    }

    .flow button.active {
      border-color: var(--green);
      background: #eaf5ee;
      box-shadow: inset 0 0 0 1px var(--green);
    }

    .flow small {
      color: var(--muted);
      font-size: 11px;
    }

    .explain {
      min-height: 132px;
      margin-top: 12px;
      padding: 14px;
      border-left: 4px solid var(--green);
      background: #f2f7f3;
      border-radius: 0 var(--radius) var(--radius) 0;
    }

    .explain strong { display: block; margin-bottom: 4px; }
    .explain p { margin: 0; color: #34443b; }

    .stack {
      display: grid;
      gap: 6px;
    }

    .stack button {
      display: flex;
      justify-content: space-between;
      align-items: center;
      text-align: left;
      min-height: 34px;
      font-size: 13px;
    }

    .stack button.active {
      border-color: var(--amber);
      background: #fff5e5;
    }

    .tag {
      border-radius: 999px;
      padding: 2px 7px;
      color: #fff;
      background: var(--green);
      font-size: 11px;
      white-space: nowrap;
    }

    .tag.hardware { background: var(--red); }
    .tag.vector { background: var(--violet); }
    .tag.software { background: var(--cyan); }

    article {
      padding: 26px 34px 42px;
    }

    article h1,
    article h2,
    article h3,
    article h4 {
      position: relative;
      scroll-margin-top: 20px;
      letter-spacing: 0;
    }

    article h1 {
      margin: 10px 0 18px;
      font-size: 34px;
      line-height: 1.15;
    }

    article h2 {
      margin: 42px 0 16px;
      padding-top: 22px;
      border-top: 1px solid var(--line);
      font-size: 25px;
      line-height: 1.25;
    }

    article h3 {
      margin: 30px 0 12px;
      font-size: 20px;
      line-height: 1.3;
      color: var(--green-dark);
    }

    article h4 {
      margin: 24px 0 10px;
      font-size: 16px;
    }

    .anchor {
      margin-left: 8px;
      color: var(--line);
      text-decoration: none;
      font-size: 0.72em;
      opacity: 0;
    }

    h1:hover .anchor,
    h2:hover .anchor,
    h3:hover .anchor,
    h4:hover .anchor { opacity: 1; }

    p { margin: 12px 0; }
    ul, ol { padding-left: 1.4rem; }
    li { margin: 4px 0; }

    code {
      border: 1px solid #dbe3dd;
      border-radius: 5px;
      padding: 0.08rem 0.32rem;
      color: #115842;
      background: #edf5ef;
      font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
      font-size: 0.92em;
    }

    .code-block {
      position: relative;
      margin: 16px 0;
      border-radius: var(--radius);
      background: var(--code-bg);
      overflow: hidden;
    }

    .code-block::before {
      content: attr(data-lang);
      position: absolute;
      left: 12px;
      top: 8px;
      color: #9fb6a8;
      font-size: 12px;
    }

    .copy-code {
      position: absolute;
      right: 8px;
      top: 8px;
      min-height: 28px;
      padding: 3px 8px;
      border-color: #395246;
      color: #d8efe0;
      background: #1a2a22;
      font-size: 12px;
      z-index: 2;
    }

    pre {
      margin: 0;
      padding: 36px 16px 16px;
      overflow: auto;
      color: var(--code-ink);
      font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
      font-size: 13px;
      line-height: 1.65;
    }

    pre code {
      border: 0;
      padding: 0;
      color: inherit;
      background: transparent;
      font-size: inherit;
    }

    mark {
      border-radius: 3px;
      padding: 0 2px;
      background: #ffe08a;
    }

    .hidden-by-search { display: none; }

    .quiz {
      margin-top: 24px;
      border: 1px solid var(--line);
      border-radius: var(--radius);
      background: #fff;
    }

    .quiz summary {
      padding: 14px 16px;
      cursor: pointer;
      font-weight: 750;
    }

    .quiz div {
      padding: 0 16px 16px;
      color: #3a443e;
    }

    @media (max-width: 980px) {
      .layout { grid-template-columns: 1fr; }
      aside {
        position: relative;
        height: auto;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      nav {
        max-height: 260px;
        overflow: auto;
      }
      main { padding: 20px 14px 64px; }
      .interactive { grid-template-columns: 1fr; padding: 16px; }
      .intro { padding: 22px 16px; }
      article { padding: 20px 16px 34px; }
      .flow { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .intro h2, article h1 { font-size: 28px; }
    }

    @media (max-width: 560px) {
      .toolbar, .stats, .flow { grid-template-columns: 1fr; }
      aside { padding: 18px 14px; }
      pre { font-size: 12px; }
    }
  </style>
</head>
<body>
  <div class="progress" id="progress"></div>
  <div class="layout">
    <aside>
      <section class="brand" aria-labelledby="doc-title">
        <h1 id="doc-title">PA3 学习手册</h1>
        <p>从 raw loader 到 PAL：保留完整细节，加入可操作的理解路径。</p>
      </section>
      <section class="stats" aria-label="文档统计">
        <div class="stat"><strong>${chapterCount}</strong><span>主章节</span></div>
        <div class="stat"><strong>${detailCount}</strong><span>细节点</span></div>
      </section>
      <label class="search" aria-label="搜索正文">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>
        <input id="search" type="search" placeholder="搜索：trap frame / brk / /dev/fb">
      </label>
      <div class="toolbar">
        <button id="expandAll" type="button">展开重点</button>
        <button id="clearSearch" type="button">清除搜索</button>
      </div>
      <nav id="toc" aria-label="目录">
        ${nav}
      </nav>
    </aside>

    <main>
      <section class="reader-shell">
        <header class="intro">
          <h2>PA3 从“能跑”到“真懂”的阅读台</h2>
          <p>左侧目录负责快速定位，搜索会在正文中保留匹配段落。下面的交互区用于反复拆解三条关键链路：系统调用、trap frame、PAL 的文件与屏幕路径。</p>
        </header>

        <section class="interactive" aria-label="关键交互学习区">
          <div class="panel">
            <header>
              <h3>系统调用全链路</h3>
              <span class="tag">点击节点</span>
            </header>
            <div class="panel-body">
              <div class="flow" id="flow">
                <button type="button" data-title="用户态接口" data-text="PAL、hello 或 libc 调用 printf/fread/fwrite/open/read/write。此时程序只看见普通函数，不知道异常和硬件细节。"><strong>用户程序</strong><small>printf / fread / NDL</small></button>
                <button type="button" data-title="libos 约定" data-text="navy-apps/libs/libos/src/nanos.c 把系统调用号放入 eax，把三个业务参数放入 ebx/ecx/edx，然后执行 int $0x80。"><strong>libos</strong><small>eax/ebx/ecx/edx</small></button>
                <button type="button" data-title="NEMU 硬件模拟" data-text="exec_int 调用 raise_intr。raise_intr 压入 EFLAGS、CS、返回 EIP，查 IDT[0x80]，跳到 AM 注册的 vecsys。"><strong>NEMU</strong><small>raise_intr / IDT</small></button>
                <button type="button" data-title="AM 现场包装" data-text="trap.S 用 pushal 保存通用寄存器，形成 trap frame，把 _RegSet* 传给 irq_handle，再转成 _EVENT_SYSCALL。"><strong>AM ASYE</strong><small>trap.S / _RegSet</small></button>
                <button type="button" data-title="内核分发" data-text="Nanos-lite 的 do_event 调用 do_syscall。do_syscall 根据 eax 中的系统调用号分发到 fs_*、mm_brk 或 _halt。"><strong>Nanos-lite</strong><small>do_syscall</small></button>
                <button type="button" data-title="文件与设备" data-text="fs_read/fs_write 用 fd 找 file_table。普通文件落到 ramdisk，/dev/fb、/dev/events、/proc/dispinfo 重定向到 device.c。"><strong>FS / Device</strong><small>file_table / IOE</small></button>
                <button type="button" data-title="返回值" data-text="内核把返回值写回 trap frame 中的 eax。trap.S popal 后执行 iret，libos 从 eax 取 ret，用户函数像普通调用一样返回。"><strong>返回用户态</strong><small>eax / iret</small></button>
                <button type="button" data-title="调试抓手" data-text="若链路断了，按顺序查：int 是否进入 vecsys、_RegSet 顺序是否对、SYSCALL_ARGx 是否读对寄存器、do_syscall 是否写回 eax。"><strong>排错顺序</strong><small>逐层定位</small></button>
              </div>
              <div class="explain" id="flowExplain">
                <strong>点击上面的节点</strong>
                <p>这里会显示该层为什么存在、变量从哪里来、最容易错在哪里。</p>
              </div>
            </div>
          </div>

          <div class="panel">
            <header>
              <h3>trap frame 栈位来源</h3>
              <span class="tag hardware">栈向低地址增长</span>
            </header>
            <div class="panel-body">
              <div class="stack" id="stack">
                <button type="button" data-title="EDI" data-text="pushal 最后压入 EDI，所以当前 esp 首先指向 EDI。_RegSet 的第一个字段应是 edi。"><span>edi</span><span class="tag software">pushal</span></button>
                <button type="button" data-title="ESI / EBP / saved ESP" data-text="pushal 继续形成 esi、ebp、原始 esp。popa 恢复时必须跳过 saved ESP，否则后续寄存器全错位。"><span>esi, ebp, esp</span><span class="tag software">pushal</span></button>
                <button type="button" data-title="EBX / EDX / ECX / EAX" data-text="系统调用号来自 eax，业务参数来自 ebx/ecx/edx。SYSCALL_ARGx 宏必须和这些字段位置一致。"><span>ebx, edx, ecx, eax</span><span class="tag software">pushal</span></button>
                <button type="button" data-title="irq / error_code" data-text="vecsys 先 push 0，再 push 0x80；进入 asm_trap 后，这两个值位于通用寄存器之后。"><span>irq, error_code</span><span class="tag vector">vecsys</span></button>
                <button type="button" data-title="EIP / CS / EFLAGS" data-text="这些由 raise_intr 模拟硬件压栈。iret 会按 EIP、CS、EFLAGS 的顺序弹出并恢复。"><span>eip, cs, eflags</span><span class="tag hardware">hardware</span></button>
              </div>
              <div class="explain" id="stackExplain">
                <strong>为什么要看顺序</strong>
                <p>因为 C 结构体只是按地址解释内存；字段顺序错，读到的系统调用号和返回地址都会错。</p>
              </div>
            </div>
          </div>
        </section>

        <article id="content">
          ${content}
          <details class="quiz">
            <summary>自测：读完后应该能回答的 6 个问题</summary>
            <div>
              <ol>
                <li>为什么 int 的返回地址必须是下一条指令地址？</li>
                <li>为什么 _RegSet 的字段顺序必须跟 trap.S 构造的栈完全一致？</li>
                <li>SYS_write 的 fd、buf、len 分别来自哪些寄存器？</li>
                <li>为什么完整文件系统后 loader 不应该继续读整个 ramdisk？</li>
                <li>/dev/fb 的 offset 为什么要先除以 4 再转坐标？</li>
                <li>PAL 的 fread 和 NDL_DrawRect 最终分别落到 Nanos-lite 的哪些函数？</li>
              </ol>
            </div>
          </details>
        </article>
      </section>
    </main>
  </div>

  <script>
    const progress = document.getElementById('progress');
    const links = [...document.querySelectorAll('.toc-link')];
    const headings = [...document.querySelectorAll('article h1, article h2, article h3')];
    const search = document.getElementById('search');
    const content = document.getElementById('content');
    const originalBlocks = [...content.children].map((node) => [node, node.innerHTML]);

    function updateProgress() {
      const scrollTop = window.scrollY;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      progress.style.width = max > 0 ? ((scrollTop / max) * 100) + '%' : '0%';
    }

    function updateActiveToc() {
      let current = headings[0]?.id;
      for (const heading of headings) {
        if (heading.getBoundingClientRect().top < 120) current = heading.id;
      }
      links.forEach((link) => link.classList.toggle('active', link.getAttribute('href') === '#' + current));
    }

    function normalize(text) {
      return text.toLowerCase();
    }

    function clearHighlights() {
      originalBlocks.forEach(([node, html]) => {
        if (!node.matches('.code-block')) node.innerHTML = html;
        node.classList.remove('hidden-by-search');
      });
    }

    function runSearch() {
      const q = search.value.trim();
      clearHighlights();
      if (!q) return;
      const escaped = q.replace(/[.*+?^$()|[\\]{}]/g, '\\\\$&');
      const re = new RegExp(escaped, 'gi');
      originalBlocks.forEach(([node]) => {
        const text = normalize(node.textContent || '');
        if (!text.includes(normalize(q)) && !node.matches('h1,h2,h3,h4')) {
          node.classList.add('hidden-by-search');
          return;
        }
        if (!node.matches('.code-block')) {
          node.innerHTML = node.innerHTML.replace(re, (match) => '<mark>' + match + '</mark>');
        }
      });
    }

    function wireExplainer(containerId, explainId) {
      const container = document.getElementById(containerId);
      const explain = document.getElementById(explainId);
      container.addEventListener('click', (event) => {
        const button = event.target.closest('button');
        if (!button) return;
        container.querySelectorAll('button').forEach((item) => item.classList.remove('active'));
        button.classList.add('active');
        explain.innerHTML = '<strong>' + button.dataset.title + '</strong><p>' + button.dataset.text + '</p>';
      });
    }

    document.querySelectorAll('.copy-code').forEach((button) => {
      button.addEventListener('click', async () => {
        const code = button.parentElement.querySelector('code').textContent;
        await navigator.clipboard.writeText(code);
        button.textContent = '已复制';
        setTimeout(() => { button.textContent = '复制'; }, 1000);
      });
    });

    document.getElementById('clearSearch').addEventListener('click', () => {
      search.value = '';
      clearHighlights();
      search.focus();
    });

    document.getElementById('expandAll').addEventListener('click', () => {
      document.querySelectorAll('details').forEach((details) => { details.open = true; });
      document.getElementById('flow')?.querySelector('button')?.click();
      document.getElementById('stack')?.querySelector('button')?.click();
    });

    search.addEventListener('input', runSearch);
    window.addEventListener('scroll', () => {
      updateProgress();
      updateActiveToc();
    }, { passive: true });

    wireExplainer('flow', 'flowExplain');
    wireExplainer('stack', 'stackExplain');
    updateProgress();
    updateActiveToc();
  </script>
</body>
</html>`;

writeFileSync(outPath, html);
console.log(outPath);
