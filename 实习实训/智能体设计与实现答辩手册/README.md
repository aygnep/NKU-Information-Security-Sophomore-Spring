# 智能体设计与实现答辩手册

面向纯小白的本地 HTML 答辩讲义。内容按照 10 页课程答辩 PPT、项目源码、11 项测试和《智能体设计与实现》实训手册交叉整理。

## 最简单的打开方式

双击本目录中的：

```text
打开答辩手册.command
```

脚本会启动本地页面并自动打开：

```text
http://127.0.0.1:4174
```

停止时回到终端窗口按 `Control + C`。

静态 HTML 成品位于：

```text
dist/client/index.html
```

由于页面还包含样式、脚本、RSC 数据和 10 张 PPT 预览，请保留整个 `dist/client/` 目录；双击启动器会用本项目的轻量 HTTP 服务正确加载这些资源。该服务会把 Vinext 在根路由发出的 `/.rsc` 请求映射到静态导出的 `index.rsc`，避免浏览器控制台出现无效的 404。

## 页面内容

- 30 秒项目介绍
- 10 页 PPT 实际预览
- 每页小白解释、推荐讲稿、指屏提示、转场句和防踩坑提醒
- 2 分钟现场演示步骤（项目演示端口为 `8765`）
- 19 个老师可能追问的问题与参考回答
- 12 个核心术语的白话解释
- 实训手册符合情况、加分项和 LangSmith 风险提示
- 答辩计时器、问题搜索、打印 / 存 PDF

## 手动运行

首次安装依赖：

```bash
npm install
```

构建：

```bash
npm run build
```

启动：

```bash
python3 serve_handbook.py --host 127.0.0.1 --port 4174 --directory dist/client
```

## 内容依据

- `../agent设计与实现/learning_path_agent/README.md`
- `../agent设计与实现/learning_path_agent/实验说明.md`
- `../agent设计与实现/learning_path_agent/app/`
- `../agent设计与实现/learning_path_agent/tests/`
- `../智能体设计与实现PPT/learning-path-deepagents_ppt169_20260721/`
- `../实训手册摘录/智能体设计与实现.md`

页面底部还提供了四份关键 Markdown 材料的本地副本。

## 事实边界

- 默认 `mock` 模式用于无网络稳定演示，不等同于真实模型调用。
- `deepagents` 模式才实际运行 `create_deep_agent`、模型、`task` 子智能体委派和四个工具。
- 异步 / 并行子智能体尚未实现，是后续扩展。
- LangSmith 已预留配置，但最终提交若严格要求响应时间截图，仍建议配置 API 后补一张真实 Trace。
