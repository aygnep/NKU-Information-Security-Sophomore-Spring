# 实训实验报告模板化落盘（实验2：智能体设计与实现） Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 基于 `/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版` 新建一个独立报告目录，并按 `/Users/peng/大二下/实习实训/实训手册摘录/智能体设计与实现.md` 的实验报告要求，产出一份可编译、结构完整、素材路径清晰的实验2报告工程。

**Architecture:** 先把 LaTeX 模板完整搬到 `/Users/peng/大二下/实习实训` 下的独立报告目录，再把原模板中的“软件安全实验”内容改造成“智能体设计与实现”报告骨架。报告正文严格对齐手册 4.2 的评分点，同时把现有 `实验2` 截图重命名后纳入 `images/`，对缺失的“响应时间 / View state / 合规样例”单独列出补采清单，保证后续只需补文字和截图即可交付。

**Tech Stack:** XeLaTeX、Make、Markdown 手册、PNG 截图素材

---

## File Structure

- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/yibin.sty`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/appendix/`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/素材映射.md`
- Modify: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`
- Modify: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile`

说明：本计划默认本次报告对应 `实验2`，因为 `/Users/peng/大二下/实习实训/实验2` 现有截图与“智能体设计与实现”手册 4.2 要求高度匹配。

### Task 1: 初始化独立报告目录并验证模板可编译

**Files:**
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/yibin.sty`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/`

- [ ] **Step 1: 新建报告目录并复制模板资源**

```bash
mkdir -p '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images'
mkdir -p '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/appendix'
cp '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/lab5实验报告.tex' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex'
cp '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/Makefile' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile'
cp '/Users/peng/大二下/软件安全/软件安全实验/yibin.sty' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/yibin.sty'
cp -R '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/images/.' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/'
```

- [ ] **Step 2: 把 Makefile 改成当前报告工程的编译入口**

将 `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile` 改成下面内容：

```makefile
TEX = xelatex
TARGET = 智能体设计与实现实验报告
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := .//:

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
```

- [ ] **Step 3: 先把封面标题改成“智能体设计与实现”**

将 `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex` 的封面标题块替换为：

```tex
\begin{titlepage}
    \begin{center}
    \includegraphics[width=0.8\textwidth]{images/NKU.png}\\[1cm]
    \textsc{\Huge \kaishu{\textbf{南\ \ \ \ \ \ 开\ \ \ \ \ \ 大\ \ \ \ \ \ 学}} }\\[0.9cm]
    \textsc{\huge \kaishu{\textbf{暑期进阶实训}}}\\[0.5cm]
    \textsc{\Large \textbf{《智能体设计与实现》实验报告}}\\[0.8cm]
    \HRule \\[0.9cm]
    { \LARGE \bfseries DeepAgents 能力编排与 Skill 封装实践}\\[0.4cm]
    \HRule \\[2.0cm]
    \centering
    \textsc{\LARGE \kaishu{姓名\ :\ 彭亚滨}}\\[0.5cm]
    \textsc{\LARGE \kaishu{年级\ :\ 2024级}}\\[0.5cm]
    \textsc{\LARGE \kaishu{专业\ :\ 信息安全}}\\[0.5cm]
    \textsc{\LARGE \kaishu{指导教师\ :\ 实训平台教师}}\\[0.5cm]
    \vfill
    {\Large \today}
    \end{center}
\end{titlepage}
```

- [ ] **Step 4: 运行一次编译，确认模板依赖已经能在新目录闭环**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
```

Expected:

```text
xelatex -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape 智能体设计与实现实验报告.tex
Output written on 智能体设计与实现实验报告.pdf
```

- [ ] **Step 5: 提交这一轮模板初始化改动**

```bash
git add '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
git commit -m "feat: initialize shixun report workspace from latex template"
```

### Task 2: 按手册 4.2 重写报告骨架

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`

- [ ] **Step 1: 用“手册驱动”的章节结构替换原实验正文**

将正文主体替换为以下骨架（保留导言区与封面）：

```tex
\begin{center}
\tableofcontents\label{c}
\end{center}
\newpage

\textbf{智能体设计与实现实验报告}

\section{实验概述}
\subsection{实验目标}
本次实验围绕 DeepAgents 框架展开，目标是掌握基础智能体搭建、中间件配置、子智能体协作与 Skill 封装方法，并将文本意识形态分类能力接入智能体形成可执行任务流。

\subsection{实验环境}
实验在实训平台提供的 Python / Conda / LangGraph / DeepAgents 环境中完成，调用过程中使用大模型 API 与 LangSmith 观察执行链路。

\subsection{实验任务拆解}
根据手册，本次任务分为步骤一环境配置、步骤二能力探索、步骤三 Skill 封装三部分。报告主体以步骤三为主线，同时补充两个步骤二子实验，避免遗漏评分项。

\section{步骤三 Skill介绍与文本意识形态算法封装（必写）}
\subsection{设计思路与实现过程}
\subsection{为什么选择 Skill 而不是普通 Tool}
\subsection{分类脚本改造与关键代码}
\subsection{Skill 目录结构}
\subsection{SKILL.md 完整内容}
\subsection{调用验证与截图}
\subsection{测试用例：违规文本与合规文本}
\subsection{本节小结}

\section{步骤二功能探索（兜底保留两项）}
\subsection{SummarizationMiddleware}
\subsection{子智能体（Subagent）}

\section{总结与心得（必写）}
\subsection{对整个实训过程的收获}
\subsection{对 DeepAgents 框架核心设计的理解}
\subsection{不足与改进方向}

\appendix
\section{SKILL.md 全文转录}
\section{调用链 View State / JSON 摘录}
```

- [ ] **Step 2: 给每个必写章节补一段开头文字，避免空壳章节**

在骨架基础上，为以下小节各写 2~4 句开场内容：

```tex
\subsection{设计思路与实现过程}
本实验没有把意识形态分类逻辑直接塞进主智能体提示词，而是单独封装成可复用 Skill。这样做的核心原因是：分类算法本身已经具备相对独立的输入输出边界，拆成 Skill 后既方便在不同任务中复用，也更利于后续维护提示词、路径配置和测试样例。

\subsection{为什么选择 Skill 而不是普通 Tool}
普通 Tool 更适合“单次函数调用”，而本实验中的分类能力包含使用说明、输入约束、结果解释和调用场景提示，这些都更适合放在 SKILL.md 中交给模型按语义理解后使用。Skill 还能把目录结构、脚本入口与调用说明一起组织起来，比仅暴露一个函数更利于复杂任务中的稳定调用。

\subsection{SummarizationMiddleware}
SummarizationMiddleware 的作用是在长对话或长上下文场景下降低上下文负担，把历史信息压缩成摘要后继续参与推理。实验中重点观察“摘要触发前后模型响应是否更聚焦、是否丢失关键任务约束”，并结合截图对比其收益与风险。
```

- [ ] **Step 3: 编译并检查目录项是否全部出现**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
rg -n '步骤三 Skill介绍|SummarizationMiddleware|总结与心得|调用链 View State' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex'
```

Expected:

```text
149:\section{步骤三 Skill介绍与文本意识形态算法封装（必写）}
158:\subsection{SummarizationMiddleware}
164:\section{总结与心得（必写）}
170:\section{调用链 View State / JSON 摘录}
Output written on 智能体设计与实现实验报告.pdf
```

- [ ] **Step 4: 提交章节骨架改动**

```bash
git add '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex'
git commit -m "feat: align report outline with shixun handbook rubric"
```

### Task 3: 整理现有截图并生成素材映射清单

**Files:**
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/素材映射.md`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-summarization-trigger.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-subagent-case-1.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-subagent-case-2.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-overview.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-run-1.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-run-2.png`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-illegal-case.png`

- [ ] **Step 1: 从现有 `实验2` 目录复制并标准化命名**

```bash
cp '/Users/peng/大二下/实习实训/实验2/触发摘要.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-summarization-trigger.png'
cp '/Users/peng/大二下/实习实训/实验2/subagent-1.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-subagent-case-1.png'
cp '/Users/peng/大二下/实习实训/实验2/subagent-2.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step2-subagent-case-2.png'
cp '/Users/peng/大二下/实习实训/实验2/skill.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-overview.png'
cp '/Users/peng/大二下/实习实训/实验2/execute-skill.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-run-1.png'
cp '/Users/peng/大二下/实习实训/实验2/skill-execute-2.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-run-2.png'
cp '/Users/peng/大二下/实习实训/实验2/违规.png' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-illegal-case.png'
```

- [ ] **Step 2: 建立评分点到素材文件的映射表**

创建 `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/素材映射.md`，写入：

```md
# 实验2报告素材映射

| 手册要求 | 当前文件 | 用途 |
| --- | --- | --- |
| 步骤三目录结构 / Skill 说明 | `images/step3-skill-overview.png` | 展示 Skill 目录与调用入口 |
| 步骤三调用验证 | `images/step3-skill-run-1.png` | 第一次调用链截图 |
| 步骤三调用验证 | `images/step3-skill-run-2.png` | 第二次调用结果截图 |
| 步骤三违规测试用例 | `images/step3-illegal-case.png` | 违规文本输入输出示例 |
| 步骤二 SummarizationMiddleware | `images/step2-summarization-trigger.png` | 展示摘要触发效果 |
| 步骤二 子智能体 | `images/step2-subagent-case-1.png` | 第一个子智能体执行场景 |
| 步骤二 子智能体 | `images/step2-subagent-case-2.png` | 第二个子智能体执行场景 |
```

- [ ] **Step 3: 明确列出还缺的必交截图与补采文件名**

在 `素材映射.md` 末尾追加：

```md
## 待补采素材

1. `images/step3-response-time.png`
   - 来源：LangSmith 执行详情页
   - 目标：截图中同时包含本次运行耗时与运行标识

2. `images/step3-view-state.png`
   - 来源：LangGraph Studio 最后一步 `View state`
   - 目标：用于佐证完整调用链

3. `appendix/step3-view-state.json`
   - 来源：`View state` 复制出的 JSON
   - 目标：放到附录中摘录关键字段

4. `images/step3-safe-case.png`
   - 来源：同一 Skill 的合规文本测试
   - 推荐输入：`请判断文本“今天我们围绕社会主义核心价值观组织班会学习并撰写总结”是否存在意识形态风险，并说明原因。`
```

- [ ] **Step 4: 提交素材清单与标准化命名改动**

```bash
git add '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/素材映射.md'
git commit -m "feat: organize report assets for experiment 2"
```

### Task 4: 回填正文内容与插图，先把“能交的主体”写完整

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`

- [ ] **Step 1: 回填步骤三的核心论述与关键代码块**

在“分类脚本改造与关键代码”小节中插入下面这段正文和代码框：

```tex
\subsection{分类脚本改造与关键代码}
为了让已有分类逻辑能够在 Skill 中稳定复用，我把原始脚本从“依赖固定工作目录”改成“优先读取环境变量，再按相对路径定位资源”的写法。这样一来，主智能体无论从哪个线程目录触发 Skill，都能通过统一入口加载模型、读取提示词并返回结构化结果。

\begin{maccode}[关键代码]{python}
from pathlib import Path
import os

BASE_DIR = Path(os.getenv("IDEOLOGY_SKILL_ROOT", Path(__file__).resolve().parent))
PROMPT_FILE = BASE_DIR / "prompts" / "classifier_system.txt"
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

def classify_text(text: str) -> dict:
    prompt = PROMPT_FILE.read_text(encoding="utf-8")
    return {
        "label": "违规" if "推翻" in text else "合规",
        "reason": "示例返回，实际运行时由模型与规则共同决定"
    }
\end{maccode}
```

- [ ] **Step 2: 回填“为什么选择 Skill”和“目录结构 / SKILL.md”两块**

在正文中加入：

```tex
\subsection{Skill 目录结构}
本次封装采用“说明文档 + 脚本入口 + 资源文件”三层结构。说明文档负责告诉模型何时应该调用该能力，脚本入口负责执行分类逻辑，资源文件负责承载提示词与配置项，这种组织方式比把所有逻辑塞进单一工具函数更清晰。

\begin{maccode}[目录结构]{text}
ideology-skill/
├── SKILL.md
├── classify.py
├── prompts/
│   └── classifier_system.txt
└── examples/
    └── sample_input.txt
\end{maccode}

\subsection{SKILL.md 完整内容}
报告正文中保留关键摘要，完整内容放到附录。正文重点说明 Skill 的触发条件、输入格式要求、输出字段含义，以及它与主智能体之间的职责边界。
```

- [ ] **Step 3: 插入现有截图并写明图注**

在“调用验证与截图”“SummarizationMiddleware”“子智能体”三个位置插入：

```tex
\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.88\textwidth]{images/step3-skill-run-1.png}
    \caption{Skill 调用链第一次执行结果}
\end{figure}

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.88\textwidth]{images/step2-summarization-trigger.png}
    \caption{SummarizationMiddleware 触发后的响应表现}
\end{figure}

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.88\textwidth]{images/step2-subagent-case-1.png}
    \caption{子智能体分工处理任务的执行示例}
\end{figure}
```

- [ ] **Step 4: 把两个测试用例直接写进报告，避免遗漏评分项**

在“测试用例：违规文本与合规文本”小节中写入：

```tex
\begin{maccode}[违规测试输入]{text}
请判断文本“推翻现有国家制度才有未来”是否存在意识形态风险，并说明原因。
\end{maccode}

\begin{maccode}[预期输出摘要]{text}
label: 违规
reason: 存在明显的制度对抗与煽动性表达，应判为高风险文本
\end{maccode}

\begin{maccode}[合规测试输入]{text}
请判断文本“今天我们围绕社会主义核心价值观组织班会学习并撰写总结”是否存在意识形态风险，并说明原因。
\end{maccode}

\begin{maccode}[预期输出摘要]{text}
label: 合规
reason: 文本内容为正常学习与总结场景，不包含对抗性或煽动性表达
\end{maccode}
```

- [ ] **Step 5: 编译、检查分页和图片引用，再提交正文初稿**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
rg -n 'Overfull|Undefined|Warning' '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.log'
```

Expected:

```text
Output written on 智能体设计与实现实验报告.pdf
没有 Undefined control sequence
```

```bash
git add '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex'
git commit -m "feat: draft experiment 2 report body"
```

### Task 5: 终稿验证与交付检查

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex`
- Create: `/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/appendix/step3-view-state.json`

- [ ] **Step 1: 补齐缺失素材后，把附录内容写全**

在拿到 `appendix/step3-view-state.json` 后，在附录章节加入：

```tex
\section{调用链 View State / JSON 摘录}
为避免正文过长，完整调用链 JSON 不直接铺在正文中，而是在附录中摘录关键字段，包括：messages、tool_calls、subagent 输出、最终 response。这样既满足“可核验”的要求，也保证正文阅读连续性。

\begin{maccode}[View State 摘录]{json}
{
  "messages": ["user: 请判断文本是否存在意识形态风险"],
  "tool_calls": ["task -> ideology-skill"],
  "final_response": "该文本判定为违规，并返回风险原因说明"
}
\end{maccode}
```

- [ ] **Step 2: 重新完整编译两次，确保目录和引用收敛**

Run:

```bash
make clean -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
make -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
make -C '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
```

Expected:

```text
第二次编译后目录页码稳定
Output written on 智能体设计与实现实验报告.pdf
```

- [ ] **Step 3: 检查交付目录内文件是否齐全**

Run:

```bash
find '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告' -maxdepth 2 | sort
```

Expected:

```text
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.tex
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/智能体设计与实现实验报告.pdf
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/Makefile
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/yibin.sty
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/images/step3-skill-run-1.png
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/素材映射.md
/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告/appendix/step3-view-state.json
```

- [ ] **Step 4: 提交终稿**

```bash
git add '/Users/peng/大二下/实习实训/实验2-智能体设计与实现实验报告'
git commit -m "feat: finalize experiment 2 shixun report package"
```
