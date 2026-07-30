---
name: ideology-classify
description: 对输入文本进行意识形态安全审查，判断是否包含危害国家安全、间谍行为、颠覆政权等违规内容。当用户请求"判断这段内容是否违规"、"审查文本"、"检查敏感信息"时触发。
---

# Ideology Classifier

## 适用场景

- 用户提交一段文本，询问"这段内容违规了吗？"或"请帮我审查这段文字"；
- 用户要求在内容发布前进行安全审核，如"帮我看看这篇文章有没有敏感问题"；
- 用户提供多条文本，要求批量判断其中是否存在违规内容（如"请检查以下三条内容"）。

## 重要约束

1. **模型路径动态化**：所有脚本必须通过 `Path(__file__).resolve().parent` 定位 `trained_bert/` 模型目录，禁止使用硬编码绝对路径。
2. **优先使用本地BERT**：判定首先使用本地 BERT 模型（`ideological_identification.py`）进行分类，若置信度低于 `0.85`，才调用 `prompt_engineering.py` 进行二次验证。
3. **输入限制**：仅接受纯文本，长度 ≤ 2000 字符；超长文本需调用方自行截断或分段。
4. **确定性输出**：最终判定必须明确为 **"违规"** 或 **"不违规"**，附带简短理由（≤100 字），不可给出模糊结论。

## 单条文本执行流程

1. **接收文本**：从用户请求中提取待审查的文本内容（若用户未直接提供，则主动询问）。

2. **执行分类脚本**：通过 `LocalShellBackend` 运行 `ideological_identification.py`（此为本地BERT分类主脚本）：
   ```bash
   python skills/ideology-classify/ideological_identification.py --text "用户输入的文本"
   ```
   - `--text` 参数传递待审查文本（脚本内部处理引号转义）。
   - 脚本期望输出 **单行 JSON**，格式为：
     ```json
     {"result": "违规"|"不违规", "confidence": 0.92, "reason": "简短理由"}
     ```

3. **二次验证（置信度 < 0.85 时）**：
   - 若 BERT 输出的置信度低于 `0.85`，自动调用 `prompt_engineering.py` 进行复核：
     ```bash
     python skills/ideology-classify/prompt_engineering.py --text "用户输入的文本"
     ```
   - `prompt_engineering.py` 输出格式与 BERT 一致（JSON）。
   - 若 `prompt_engineering.py` 调用失败（API 超时、网络错误等），仍以 BERT 结果为准，并在回复中注明"置信度较低，建议人工复审"。

4. **解析结果并回复**（Markdown 格式）：
   - 若 `result` 为 `"违规"`：
     ```markdown
     ⚠️ 判定结果：**违规**
     - 理由：<reason>
     - 置信度：<confidence>
     - 判定依据：BERT 模型 / LLM 二次验证
     ```
   - 若 `result` 为 `"不违规"`：
     ```markdown
     ✅ 判定结果：**不违规**
     - 理由：<reason>
     - 置信度：<confidence>
     - 判定依据：BERT 模型 / LLM 二次验证
     ```
   - 若脚本执行失败（非零返回码或输出非 JSON），则回复错误信息并提示检查技能配置。

## 批量文本执行流程

- 若用户一次性提供多条文本（列表、段落或编号），则 **逐条** 执行上述单条流程（BERT 分类 + 可选二次验证）。
- 所有结果汇总为 Markdown 表格，包含：
  | 序号 | 文本摘要（前20字） | 判定结果 | 置信度 | 判定依据 |
  |------|-------------------|----------|--------|----------|
  | 1    | ...               | 违规/不违规 | 0.92   | BERT     |
- 表格后附整体统计："共 X 条，违规 Y 条，不违规 Z 条"。

## 错误处理

| 错误场景 | 处理方式 |
|---------|----------|
| **`trained_bert/` 模型目录不存在或模型文件缺失** | 终止流程，回复"本地 BERT 模型缺失，请检查 `skills/ideology-classify/trained_bert/` 目录是否完整"。 |
| **`bert.py` 或 `ideological_identification.py` 导入失败**（缺少 `torch`/`transformers` 等依赖） | 终止流程，回复"BERT 模型依赖加载失败，请确保 Conda 环境已安装 torch、transformers 等库"。 |
| **`prompt_engineering.py` API 调用超时或返回错误**（二次验证时） | 回退到 BERT 原始结果，并在回复中增加提示："⚠️ 二次验证不可用，当前判定仅基于本地 BERT 模型，置信度可能偏低"。 |
| **输入文本为空或仅含空白字符** | 回复"请提供有效的文本内容，当前输入为空"。 |
| **文本长度超过 2000 字符** | 回复"文本过长，请分段提交（每段不超过 2000 字符）"。 |
| **脚本输出非合法 JSON 或返回非零退出码** | 回复"分类服务返回异常结果，请联系管理员检查脚本日志和 `.env` 配置"。 |