# ExamPass v2.0 优化版数据库复习包

本目录使用 `/Users/peng/Claude-sources/ExamPass-Assistant` 的 v2.0 模板能力重新组织资料：

- 每章为合并页：知识清单 + 章节测试同一 HTML，顶部 tab 切换。
- 笔记按 v2.0 教学弧组织：Hook -> 一句话结论 -> Why -> What -> How -> Checkpoint。
- 右侧对照栏使用 `/Users/peng/college-sources/2-DBMS-note/pics` 的中文源笔记图片素材。
- 章节测验补了真题式综合题：ER 表格/DDL、SQL 手算、范式完整推导、查询优化、恢复并发授权。
- 主观题提交后会显示完整参考答案与评分点，用于自评复盘。

说明：当前磁盘未找到数据库课程的成套中文版 `.ppt/.pptx`；因此本版使用 `2-DBMS-note` 的中文图解作为 v2.0 对照栏素材，英文课件只作为考点参考。

推荐顺序：

1. `00-v2整体认知链路.html`
2. `01-v2ER与关系模型.html`
3. `02-v2SQL与关系代数.html`
4. `03-v2范式与分解.html`
5. `04-v2查询处理与优化.html`
6. `05-v2恢复并发授权.html`
7. `99-v2模拟期末测验.html`
8. `99-v2模拟期末答案速查.html`

重生成命令：

```bash
python3 /Users/peng/大二下/数据库/期末复习输出/exampass_v2_optimized/generate_v2_optimized.py
```
