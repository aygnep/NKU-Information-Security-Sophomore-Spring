---
name: ai-interaction-records
description: Record, summarize, and maintain Markdown logs of user-AI interactions in a project's docs/AI交互记录 directory. Use this skill when the user asks to记录AI交互, 保存本次对话, 生成AI交互记录, 归档讨论过程, 沉淀AI协作记录, or document decisions, implementation, review, troubleshooting, testing, or documentation work done with AI.
metadata:
  short-description: Record AI collaboration logs
---

# AI Interaction Records

Use this skill to create concise Markdown records of user-AI collaboration in the current project.

## Storage Location

1. Locate the project root:
   - Prefer `git rev-parse --show-toplevel` when the workspace is inside a Git repository.
   - Otherwise use the current working directory.
2. Store records under:

```text
docs/AI交互记录/
```

3. If the directory or category folder does not exist, create it.

## Categories

Choose exactly one category unless the user explicitly asks for a different structure:

```text
需求讨论
架构决策
代码实现
代码审查
排障记录
测试验证
文档整理
```

Selection guidance:

- `需求讨论`: goals, requirements, scope, user stories, acceptance criteria, product behavior.
- `架构决策`: technical direction, module boundaries, data flow, interfaces, tradeoffs, ADR-like conclusions.
- `代码实现`: coding changes, refactors, feature implementation, configuration changes.
- `代码审查`: review findings, risk analysis, requested changes, review responses.
- `排障记录`: errors, failed commands, debugging, root cause analysis, recovery steps.
- `测试验证`: test plans, verification results, QA notes, reproduction/validation records.
- `文档整理`: documentation writing, README updates, specs, guides, generated summaries.

If several categories seem plausible, choose the one that best describes the primary outcome. For example, a debugging session that ends with a code fix should be `排障记录` when the root cause is the important knowledge, and `代码实现` when the implementation is the main deliverable.

## File Naming

Use this format:

```text
YYYY-MM-DD_HHmm_简短主题.md
```

Rules:

- Use the user's local date and time when available.
- Keep `简短主题` between 6 and 24 Chinese characters when practical.
- Make the topic specific enough to scan later, such as `设计AI交互记录skill` or `修复登录超时问题`.
- Remove path separators, shell metacharacters, trailing punctuation, and repeated spaces from the topic.
- Do not overwrite existing records. If a filename already exists, append `_02`, `_03`, etc.

Example:

```text
docs/AI交互记录/架构决策/2026-05-08_1430_设计AI交互记录skill.md
```

## Markdown Template

Create records with this structure:

```markdown
# 简短主题

- 时间：YYYY-MM-DD HH:mm
- 分类：需求讨论 / 架构决策 / 代码实现 / 代码审查 / 排障记录 / 测试验证 / 文档整理
- 状态：草稿 / 进行中 / 已完成
- 参与者：User / AI
- 关联文件：
- 关联任务：

## 背景

说明本次交互为什么发生，项目处于什么上下文。

## 用户诉求

概括用户明确提出的目标、限制和偏好。

## 交互摘要

按时间或逻辑顺序总结关键讨论，不记录整段原始聊天。

## 关键决策

- 决策：
  理由：

## 执行记录

- 操作：
  结果：

## 涉及文件

- `path/to/file`

## 结果

说明最终完成了什么、留下了什么产物、验证了什么。

## 后续行动

- [ ] 待办事项
```

## Writing Rules

- Write in Chinese by default, unless the project or user asks for another language.
- Summarize the collaboration; do not paste the full conversation unless explicitly requested.
- Separate facts, decisions, assumptions, and open questions.
- Keep entries concise but useful for a future maintainer who did not participate in the conversation.
- Use relative paths from the project root for files.
- When commands or tests were run, record only meaningful commands and outcomes.
- When no associated file, task, or follow-up exists, write `无`.
- Do not invent missing details. Use `未提及` or omit optional details when the conversation does not support them.
- Preserve user privacy and secrets. Redact tokens, credentials, private keys, internal URLs, and personal data unless the user explicitly asks to include them.

## Workflow

1. Identify the record category and concise topic.
2. Ensure `docs/AI交互记录/<分类>/` exists.
3. Generate a non-conflicting filename with `YYYY-MM-DD_HHmm_简短主题.md`.
4. Write the Markdown record using the template.
5. Tell the user the created file path and the chosen category.
