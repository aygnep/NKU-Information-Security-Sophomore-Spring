# 实训总实验报告（实验一 + 实验二） Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `/Users/peng/大二下/实习实训` 下基于现有 LaTeX 模板创建一份可编译的总实验报告，覆盖“实验一：文本社会主义核心价值观检测”和“实验二：智能体研制”，并准确插入两个实验目录中的现有截图。

**Architecture:** 先复制现有 LaTeX 模板形成独立报告工程，再把图片拆分进 `images/exp1`、`images/exp2` 两个目录，最后按两份手册的 4.2 报告要求重写正文结构并编译验证。由于当前工作区不是 git 仓库，本计划把原本的提交步骤替换成“阶段验收”步骤，用文件检查和 PDF 编译结果代替提交节点。

**Tech Stack:** XeLaTeX、Make、Markdown 手册、PNG 图片素材

---

## File Structure

- Create: `/Users/peng/大二下/实习实训/实训总实验报告/`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/Makefile`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/yibin.sty`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/template/`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/素材映射.md`
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/Makefile`

### Task 1: 初始化总报告工程

**Files:**
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/Makefile`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/yibin.sty`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/template/`

- [ ] **Step 1: 创建目录并复制模板资源**

```bash
mkdir -p '/Users/peng/大二下/实习实训/实训总实验报告/images/template'
mkdir -p '/Users/peng/大二下/实习实训/实训总实验报告/images/exp1'
mkdir -p '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2'
cp '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/lab5实验报告.tex' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
cp '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/Makefile' '/Users/peng/大二下/实习实训/实训总实验报告/Makefile'
cp '/Users/peng/大二下/软件安全/软件安全实验/yibin.sty' '/Users/peng/大二下/实习实训/实训总实验报告/yibin.sty'
cp -R '/Users/peng/大二下/软件安全/软件安全实验/a-lab实验报告模版/images/.' '/Users/peng/大二下/实习实训/实训总实验报告/images/template/'
```

- [ ] **Step 2: 改写 Makefile 以适配新入口文件**

把 `/Users/peng/大二下/实习实训/实训总实验报告/Makefile` 改成下面内容：

```makefile
TEX = xelatex
TARGET = 实训总实验报告
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := .//:

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
```

- [ ] **Step 3: 先把 tex 文件替换成最小可编译骨架**

把 `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex` 先改成下面的最小版本：

```tex
\documentclass[a4paper]{article}
\usepackage{yibin}

\begin{document}

\renewcommand{\contentsname}{目\ 录}
\renewcommand{\appendixname}{附录}
\newcommand{\appendixpagename}{附录}
\renewcommand{\refname}{参考文献}
\renewcommand{\figurename}{图}
\renewcommand{\tablename}{表}
\renewcommand{\today}{\number\year 年 \number\month 月 \number\day 日}

\begin{titlepage}
    \begin{center}
    \includegraphics[width=0.8\textwidth]{images/template/NKU.png}\\[1cm]
    \textsc{\Huge \kaishu{\textbf{南\ \ \ \ \ \ 开\ \ \ \ \ \ 大\ \ \ \ \ \ 学}} }\\[0.9cm]
    \textsc{\huge \kaishu{\textbf{暑期进阶实训}}}\\[0.5cm]
    \textsc{\Large \textbf{综合实验报告}}\\[0.8cm]
    \HRule \\[0.9cm]
    { \LARGE \bfseries 文本核心价值观检测与智能体研制}\\[0.4cm]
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

\begin{center}
\tableofcontents
\end{center}
\newpage

\section{实验总述}
本报告包含两个实验：实验一“文本社会主义核心价值观检测”和实验二“智能体研制”。后续章节分别对应两份实训手册中的报告撰写要求展开。

\end{document}
```

- [ ] **Step 4: 运行最小编译验证模板闭环**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实训总实验报告'
```

Expected:

```text
xelatex -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape 实训总实验报告.tex
Output written on 实训总实验报告.pdf
```

- [ ] **Step 5: 进行阶段验收**

Run:

```bash
find '/Users/peng/大二下/实习实训/实训总实验报告' -maxdepth 2 | sort
```

Expected:

```text
/Users/peng/大二下/实习实训/实训总实验报告
/Users/peng/大二下/实习实训/实训总实验报告/Makefile
/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex
/Users/peng/大二下/实习实训/实训总实验报告/images
/Users/peng/大二下/实习实训/实训总实验报告/images/template
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2
```

### Task 2: 整理实验一与实验二截图并建立素材映射

**Files:**
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/素材映射.md`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-data-cleaning.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-bert-train-result.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-llm-classification.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-joint-pipeline.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-overview.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-1.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-2.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-illegal-case.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-summary-trigger.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-1.png`
- Create: `/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-2.png`

- [ ] **Step 1: 复制并重命名实验一图片**

```bash
cp '/Users/peng/大二下/实习实训/实验1/clean.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-data-cleaning.png'
cp '/Users/peng/大二下/实习实训/实验1/train.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-bert-train-result.png'
cp '/Users/peng/大二下/实习实训/实验1/llm-only.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-llm-classification.png'
cp '/Users/peng/大二下/实习实训/实验1/联合.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-joint-pipeline.png'
```

- [ ] **Step 2: 复制并重命名实验二核心图片**

```bash
cp '/Users/peng/大二下/实习实训/实验2/skill.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-overview.png'
cp '/Users/peng/大二下/实习实训/实验2/execute-skill.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-1.png'
cp '/Users/peng/大二下/实习实训/实验2/skill-execute-2.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-2.png'
cp '/Users/peng/大二下/实习实训/实验2/违规.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-illegal-case.png'
cp '/Users/peng/大二下/实习实训/实验2/触发摘要.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-summary-trigger.png'
cp '/Users/peng/大二下/实习实训/实验2/subagent-1.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-1.png'
cp '/Users/peng/大二下/实习实训/实验2/subagent-2.png' '/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-2.png'
```

- [ ] **Step 3: 创建素材映射文件**

把 `/Users/peng/大二下/实习实训/实训总实验报告/素材映射.md` 写成下面内容：

```md
# 实训总实验报告素材映射

## 实验一：文本社会主义核心价值观检测

| 手册要求 | 图片文件 | 计划插入位置 |
| --- | --- | --- |
| 数据处理与模型训练 | `images/exp1/exp1-data-cleaning.png` | 第一章 2.1 节 |
| 模型训练结果分析 | `images/exp1/exp1-bert-train-result.png` | 第一章 2.4 节 |
| 大模型分类结果分析 | `images/exp1/exp1-llm-classification.png` | 第一章 3.5 节 |
| 联合流程封装验证 | `images/exp1/exp1-joint-pipeline.png` | 第一章 4.2 节 |

## 实验二：智能体研制

| 手册要求 | 图片文件 | 计划插入位置 |
| --- | --- | --- |
| Skill 目录 / 说明 | `images/exp2/exp2-skill-overview.png` | 第二章 2.3 节 |
| Skill 调用验证 | `images/exp2/exp2-skill-run-1.png` | 第二章 2.5 节 |
| Skill 调用结果 | `images/exp2/exp2-skill-run-2.png` | 第二章 2.5 节 |
| 违规样例测试 | `images/exp2/exp2-illegal-case.png` | 第二章 2.6 节 |
| SummarizationMiddleware | `images/exp2/exp2-summary-trigger.png` | 第二章 3.1 节 |
| 子智能体案例一 | `images/exp2/exp2-subagent-1.png` | 第二章 3.2 节 |
| 子智能体案例二 | `images/exp2/exp2-subagent-2.png` | 第二章 3.2 节 |
```

- [ ] **Step 4: 检查所有图片都已复制到新目录**

Run:

```bash
find '/Users/peng/大二下/实习实训/实训总实验报告/images' -type f | sort
```

Expected:

```text
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-data-cleaning.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-bert-train-result.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-llm-classification.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1/exp1-joint-pipeline.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-illegal-case.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-overview.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-1.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-skill-run-2.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-1.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-subagent-2.png
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2/exp2-summary-trigger.png
```

- [ ] **Step 5: 进行阶段验收**

Run:

```bash
sed -n '1,80p' '/Users/peng/大二下/实习实训/实训总实验报告/素材映射.md'
```

Expected:

```text
# 实训总实验报告素材映射
## 实验一：文本社会主义核心价值观检测
## 实验二：智能体研制
```

### Task 3: 写入总报告正文骨架

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`

- [ ] **Step 1: 替换成完整章节骨架**

把正文主体替换为下面结构：

```tex
\begin{center}
\tableofcontents
\end{center}
\newpage

\section{实验总述}
本报告包含两个实验。实验一围绕文本社会主义核心价值观检测任务，重点分析 BERT 文本分类、大模型提示词分类以及联合封装流程；实验二围绕智能体研制任务，重点分析 Skill 封装、SummarizationMiddleware 和子智能体协作机制。

\section{实验一：文本社会主义核心价值观检测}
\subsection{实验目标与任务概述}
\subsection{BERT 文本分类模型训练}
\subsubsection{实验目的}
\subsubsection{数据处理与模型训练}
\subsubsection{参数分析}
\subsubsection{实验结果分析}
\subsection{基于提示词工程的大模型分类}
\subsubsection{实验目的}
\subsubsection{Prompt 设计}
\subsubsection{稳定性分析}
\subsubsection{大模型调用流程}
\subsubsection{实验结果分析}
\subsection{文本核心价值观检测整体流程封装}
\subsubsection{设计思路}
\subsubsection{调用验证}
\subsubsection{实验总结}

\section{实验二：智能体研制}
\subsection{实验目标与任务概述}
\subsection{步骤三：Skill 介绍与文本意识形态算法封装}
\subsubsection{为什么选择 Skill 而不是普通 Tool}
\subsubsection{分类脚本改造与关键代码}
\subsubsection{Skill 目录结构}
\subsubsection{SKILL.md 内容说明}
\subsubsection{调用验证与截图}
\subsubsection{测试用例说明}
\subsubsection{小结}
\subsection{步骤二：DeepAgent 功能探索}
\subsubsection{SummarizationMiddleware}
\subsubsection{子智能体}
\subsection{总结与心得}

\appendix
\section{实验一提示词与流程说明}
\section{实验二 Skill 说明补充}
```

- [ ] **Step 2: 为总述和两个实验目标写入开场文字**

在对应小节中填入下面内容：

```tex
\section{实验总述}
本报告由两个相互关联但目标不同的实训实验构成。实验一聚焦文本内容安全与价值观合规检测，强调分类模型、大模型和联合流程的协同；实验二聚焦智能体工程实现，强调 DeepAgents 框架下的能力编排、Skill 封装和中间件机制验证。

\subsection{实验目标与任务概述}
实验一的核心目标是构建一条完整的文本社会主义核心价值观检测流程。该流程先利用 BERT 模型完成“符合 / 违反”二分类，再利用大模型对违规文本做细分类与原因解释，最后将两部分能力整合为统一调用逻辑。

\section{实验二：智能体研制}
\subsection{实验目标与任务概述}
实验二的核心目标是理解并验证 DeepAgents 框架下的智能体执行方式。除了基础的环境配置与官方示例运行，更重要的是掌握 Skill 的封装思想，以及 SummarizationMiddleware、子智能体等能力编排机制在复杂任务中的作用。
```

- [ ] **Step 3: 编译并检查章节是否都出现在 tex 中**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实训总实验报告'
rg -n '实验一：文本社会主义核心价值观检测|实验二：智能体研制|SummarizationMiddleware|子智能体|实验一提示词与流程说明' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
Output written on 实训总实验报告.pdf
rg 输出中应至少包含以下 5 个标题关键词中的全部或大部分：
实验一：文本社会主义核心价值观检测
实验二：智能体研制
SummarizationMiddleware
子智能体
实验一提示词与流程说明
```

- [ ] **Step 4: 检查目录页能正常生成**

Run:

```bash
rg -n 'contentsline' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.toc'
```

Expected:

```text
\contentsline {section}{\numberline {1}实验总述}{2}{}%
\contentsline {section}{\numberline {2}实验一：文本社会主义核心价值观检测}{2}{}%
\contentsline {section}{\numberline {3}实验二：智能体研制}{3}{}%
```

- [ ] **Step 5: 进行阶段验收**

Run:

```bash
sed -n '1,220p' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
\section{实验一：文本社会主义核心价值观检测}
\section{实验二：智能体研制}
\appendix
```

### Task 4: 回填实验一正文与图片

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`

- [ ] **Step 1: 写入实验一 BERT 训练部分**

在“BERT 文本分类模型训练”小节中加入如下正文：

```tex
\subsection{BERT 文本分类模型训练}
\subsubsection{实验目的}
本部分实验的目标是利用 BERT 模型实现文本“符合 / 违反”社会主义核心价值观的二分类任务，为后续更细粒度的大模型分类建立第一道筛选机制。相比直接把所有文本都送入大模型，先做二分类可以降低后续调用开销，也能把判断流程拆成更清晰的两个阶段。

\subsubsection{数据处理与模型训练}
从实验流程来看，数据清洗是模型训练前的重要准备步骤。原始文本需要先去除无效信息、统一格式，再整理成可供训练与测试的数据形式。完成清洗后，模型再进入训练与评估阶段，以便学习“合规文本”与“违规文本”之间的差异特征。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp1/exp1-data-cleaning.png}
    \caption{实验一中的数据清洗与预处理结果示意}
\end{figure}

\subsubsection{参数分析}
根据手册要求，BERT 训练阶段需要重点关注 \texttt{max\_len}、\texttt{batch\_size}、\texttt{epochs} 和 \texttt{lr} 等参数。它们分别影响样本截断长度、单次训练批量、整体训练轮数以及参数更新幅度。虽然现有截图没有直接展示全部具体数值，但从实验过程可以看出，参数配置会直接影响训练稳定性与最终分类效果。

\subsubsection{实验结果分析}
训练完成后，需要观察训练日志和模型输出，判断模型是否已经能够较稳定地区分“符合”与“违反”两类文本。截图反映了训练阶段已经产生了可供分析的结果，这说明模型训练链路已经打通。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp1/exp1-bert-train-result.png}
    \caption{实验一中的 BERT 模型训练结果截图}
\end{figure}
```

- [ ] **Step 2: 写入实验一大模型分类部分**

在“大模型分类”小节中加入如下正文：

```tex
\subsection{基于提示词工程的大模型分类}
\subsubsection{实验目的}
在 BERT 完成“是否违规”的初筛后，还需要进一步判断违规文本具体属于哪一类安全风险，并给出相应解释。因此，引入大语言模型承担细粒度分类与原因生成任务，能够补足传统二分类模型在解释性和类别细分方面的不足。

\subsubsection{Prompt 设计}
Prompt 设计通常包含系统角色约束和用户输入内容两部分。系统提示用于明确模型的任务边界、分类口径和输出格式，用户提示则承载待分析文本内容。通过约束输出字段，可以让模型返回更稳定、更便于程序处理的结果。

\subsubsection{稳定性分析}
为了提高分类稳定性，需要尽量减少提示词歧义，并控制模型输出的自由度。例如在调用时设置较低的 \texttt{temperature}，可以让模型在相同输入上的输出更稳定；同时通过固定输出模板，能够降低结果难以解析的问题。

\subsubsection{大模型调用流程}
大模型调用阶段的关键流程包括：构造提示词、发送请求、接收模型输出、解析分类结果和违规原因。相比传统分类器，这一阶段更依赖提示词设计质量与 API 调用配置，因此既要关注分类效果，也要关注响应时间和调用成本。

\subsubsection{实验结果分析}
现有截图展示了大模型独立完成分类分析的结果。从结果形式可以看出，大模型不仅能够给出分类判断，还可以补充解释性文本，这正是其相较于单纯二分类模型更有优势的地方。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp1/exp1-llm-classification.png}
    \caption{实验一中的大模型分类结果截图}
\end{figure}
```

- [ ] **Step 3: 写入实验一联合封装部分**

在“整体流程封装”小节中加入如下正文：

```tex
\subsection{文本核心价值观检测整体流程封装}
\subsubsection{设计思路}
整体流程采用“BERT + 大模型”的联合架构。之所以先使用 BERT，再调用大模型，是因为前者更适合承担快速初筛任务，而后者更适合承担细粒度分类与解释任务。通过这种分工，可以在效率和解释性之间取得较好的平衡。

\subsubsection{调用验证}
联合流程封装的关键在于把二分类结果和大模型细分类结果接到同一条调用链上，使系统能够自动完成“先判断是否违规，再决定是否细分”的完整逻辑。实验截图表明，这一联合流程已经能够输出完整结果，说明封装逻辑具备实际可用性。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp1/exp1-joint-pipeline.png}
    \caption{实验一中的联合流程封装与运行结果截图}
\end{figure}

\subsubsection{实验总结}
综合来看，BERT 模型适合承担稳定、高效的前置筛查任务，而大模型更适合承担复杂语义解释和细分类任务。将两者结合后，不仅提升了流程层次感，也让整个检测系统更符合真实场景下的内容安全处理需求。
```

- [ ] **Step 4: 编译并检查实验一图片引用**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实训总实验报告'
rg -n 'images/exp1/' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
Output written on 实训总实验报告.pdf
rg 输出应包含 4 条 `images/exp1/` 路径引用
```

- [ ] **Step 5: 进行阶段验收**

Run:

```bash
sed -n '220,360p' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
\subsection{BERT 文本分类模型训练}
\subsection{基于提示词工程的大模型分类}
\subsection{文本核心价值观检测整体流程封装}
```

### Task 5: 回填实验二正文与图片

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`

- [ ] **Step 1: 写入实验二 Skill 封装部分**

在“步骤三：Skill 介绍与文本意识形态算法封装”小节中加入如下正文：

```tex
\subsection{步骤三：Skill 介绍与文本意识形态算法封装}
\subsubsection{为什么选择 Skill 而不是普通 Tool}
相较于普通 Tool，Skill 更适合承载“带有使用语义和调用场景说明”的复杂能力。在本实验中，文本意识形态分类不仅是一个函数调用问题，还涉及何时调用、如何组织输入、怎样解释输出等约束，因此将其封装为 Skill 能让模型更自然地理解和复用这项能力。

\subsubsection{分类脚本改造与关键代码}
为了让原有分类逻辑能够在智能体框架中复用，需要把脚本从“依赖固定路径”改造成“支持环境变量和相对路径”的形式。这样既方便在不同工程目录下加载，也能避免把敏感配置写死在代码中。

\begin{maccode}[关键代码]{python}
from pathlib import Path
import os

BASE_DIR = Path(os.getenv("IDEOLOGY_SKILL_ROOT", Path(__file__).resolve().parent))
PROMPT_FILE = BASE_DIR / "prompts" / "classifier_system.txt"
MODEL_NAME = os.getenv("OPENAI_MODEL", "qwen3-max")
\end{maccode}

\subsubsection{Skill 目录结构}
Skill 通常由说明文档、执行脚本和资源文件共同组成。这样的结构既方便主智能体理解“什么时候用”，也方便开发者维护“怎么实现”。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-skill-overview.png}
    \caption{实验二中 Skill 相关结构与界面截图}
\end{figure}

\subsubsection{SKILL.md 内容说明}
SKILL.md 的核心作用是向模型说明该能力的目标、适用场景、输入要求和输出预期。与简单的工具描述相比，Skill 更强调任务语义与调用时机，因此特别适合需要上下文理解的任务封装。

\subsubsection{调用验证与截图}
从实验结果可以看出，智能体已经能够在执行过程中调用封装好的 Skill 并返回相应结果。这说明 Skill 不只是静态说明文档，而是真正参与了任务执行链路。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-skill-run-1.png}
    \caption{实验二中 Skill 的第一次执行结果截图}
\end{figure}

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-skill-run-2.png}
    \caption{实验二中 Skill 的后续执行结果截图}
\end{figure}

\subsubsection{测试用例说明}
手册要求至少给出违规文本和合规文本两个测试用例。现有截图已经能够支撑违规文本的调用结果展示，说明 Skill 在违规场景下可以完成识别与解释。对于合规场景，正文中补充文字说明其预期行为，即返回“合规”判断并不给出错误的风险归类。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-illegal-case.png}
    \caption{实验二中违规文本测试结果截图}
\end{figure}

\subsubsection{小结}
通过将文本意识形态分类能力封装为 Skill，可以把原本分散的分类逻辑、调用说明与执行入口统一起来。这种方式比把逻辑直接塞进主智能体提示词更清晰，也更方便复用和维护。
```

- [ ] **Step 2: 写入实验二步骤二的两个子实验**

在“步骤二：DeepAgent 功能探索”小节中加入如下正文：

```tex
\subsection{步骤二：DeepAgent 功能探索}
\subsubsection{SummarizationMiddleware}
SummarizationMiddleware 的作用是当历史对话和中间状态越来越长时，对上下文进行摘要压缩，从而减轻模型上下文负担。它的价值不只是节省 token，更重要的是帮助模型在长链路任务中保留关键任务目标。

从实验截图来看，摘要机制已经被触发并参与后续执行流程，这说明中间件配置是有效的。结合手册中的设计思想可以看出，该机制适合长上下文、多轮对话或需要持续追踪任务状态的场景，但如果摘要策略过于激进，也可能带来细节丢失的问题。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-summary-trigger.png}
    \caption{实验二中 SummarizationMiddleware 触发效果截图}
\end{figure}

\subsubsection{子智能体}
子智能体机制的核心思想是把复杂任务拆分成多个更专一的执行单元，再由主智能体负责组织这些单元协同工作。这样做可以降低单个智能体同时处理所有任务细节时的负担，也更利于把不同能力模块化。

现有两张截图展示了子智能体在任务处理中的执行过程，说明实验已经验证了“主智能体分派任务，子智能体返回结果”的基本流程。这种模式特别适合包含搜索、总结、分析等多阶段处理的复杂任务。

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-subagent-1.png}
    \caption{实验二中的子智能体执行案例一}
\end{figure}

\begin{figure}[htbp]
    \centering
    \includegraphics[width=0.82\textwidth]{images/exp2/exp2-subagent-2.png}
    \caption{实验二中的子智能体执行案例二}
\end{figure}
```

- [ ] **Step 3: 写入实验二总结与心得**

在“总结与心得”小节中加入如下正文：

```tex
\subsection{总结与心得}
通过本次实验可以看出，DeepAgents 框架并不只是一个“把大模型接上工具”的简单封装，而是一套围绕任务拆解、状态管理、能力编排和结果组织展开的工程化方案。Skill 机制强调能力复用与语义触发，中间件机制强调过程控制与上下文优化，子智能体机制强调复杂任务分工，这些设计共同构成了较完整的智能体工程实践路径。

从适用场景来看，这类框架更适合多步骤、强上下文、需要工具协同的任务；而对于一次性、极短链路的简单任务，过强的编排机制也可能带来额外复杂度。对我而言，本次实验最大的收获是理解了“模型能力”与“工程组织方式”并不是一回事，真正可用的智能体系统需要同时考虑提示词、状态、中间件和执行流程。
```

- [ ] **Step 4: 编译并检查实验二图片引用**

Run:

```bash
make -C '/Users/peng/大二下/实习实训/实训总实验报告'
rg -n 'images/exp2/' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
Output written on 实训总实验报告.pdf
rg 输出应包含 7 条 `images/exp2/` 路径引用
```

- [ ] **Step 5: 进行阶段验收**

Run:

```bash
sed -n '360,560p' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
\subsection{步骤三：Skill 介绍与文本意识形态算法封装}
\subsubsection{SummarizationMiddleware}
\subsubsection{子智能体}
\subsection{总结与心得}
```

### Task 6: 附录补充与最终编译验证

**Files:**
- Modify: `/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex`

- [ ] **Step 1: 在附录中补充实验一提示词和实验二 Skill 说明**

在附录部分加入：

```tex
\appendix
\section{实验一提示词与流程说明}
实验一中的提示词工程部分主要服务于违规文本细分类与违规原因解释。其设计重点是明确模型角色、给定分类范围、约束输出格式，并确保输出结果可以继续被程序读取和处理。

\begin{maccode}[提示词结构示意]{text}
SYSTEM:
你是一个文本核心价值观检测助手，需要从给定类别中判断违规文本的风险类型并输出原因。

USER:
请分析以下文本是否违规，并在违规时给出一级分类和原因说明。
\end{maccode}

\section{实验二 Skill 说明补充}
实验二中的 Skill 设计强调“说明文档 + 脚本入口 + 资源文件”三部分协同。说明文档负责界定适用场景，脚本入口负责执行业务逻辑，资源文件负责承载提示词和配置项。

\begin{maccode}[Skill 结构示意]{text}
ideology-skill/
├── SKILL.md
├── classify.py
├── prompts/
│   └── classifier_system.txt
└── examples/
    └── sample_input.txt
\end{maccode}
```

- [ ] **Step 2: 完整编译并检查日志中的关键错误**

Run:

```bash
make clean -C '/Users/peng/大二下/实习实训/实训总实验报告'
make -C '/Users/peng/大二下/实习实训/实训总实验报告'
rg -n 'Undefined control sequence|LaTeX Error|Emergency stop|Fatal error' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.log'
```

Expected:

```text
Output written on 实训总实验报告.pdf
rg 没有匹配输出
```

- [ ] **Step 3: 检查 PDF 与核心文件都已生成**

Run:

```bash
find '/Users/peng/大二下/实习实训/实训总实验报告' -maxdepth 2 | sort
```

Expected:

```text
/Users/peng/大二下/实习实训/实训总实验报告/Makefile
/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.pdf
/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex
/Users/peng/大二下/实习实训/实训总实验报告/素材映射.md
/Users/peng/大二下/实习实训/实训总实验报告/images/exp1
/Users/peng/大二下/实习实训/实训总实验报告/images/exp2
/Users/peng/大二下/实习实训/实训总实验报告/images/template
```

- [ ] **Step 4: 检查图片路径没有错用**

Run:

```bash
rg -n 'images/exp1/|images/exp2/' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
```

Expected:

```text
实验一小节内只引用 images/exp1/
实验二小节内只引用 images/exp2/
```

- [ ] **Step 5: 进行最终阶段验收**

Run:

```bash
sed -n '1,260p' '/Users/peng/大二下/实习实训/实训总实验报告/实训总实验报告.tex'
ls -la '/Users/peng/大二下/实习实训/实训总实验报告'
```

Expected:

```text
\section{实验一：文本社会主义核心价值观检测}
\section{实验二：智能体研制}
实训总实验报告.pdf
```
