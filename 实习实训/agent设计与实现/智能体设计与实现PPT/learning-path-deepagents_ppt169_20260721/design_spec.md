<!-- ppt-master-schema: design-spec/v1 -->
# Learning Path DeepAgents - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | Learning Path DeepAgents 课程答辩 |
| Canvas Format | PPT 16:9 (1280×720) |
| Page Count | 10 |
| Target Audience | 《智能体设计与实现》课程教师与同学 |
| Communication Intent | 先解释初版缺口，再展示整改后的真实架构、执行证据和验证结果，证明项目满足课程手册对智能体工程实现的要求 |
| Desired Audience Outcome | 能够清楚判断项目真实使用了 DeepAgents、工具链、子智能体与跨会话记忆，并理解各能力如何协同 |
| Core Message / Ask / Action | 项目已从普通 Python 类顺序调用升级为可审计、可持久化、可重复验证的 DeepAgents 学习路径系统 |
| Delivery Context | 8–10 分钟课堂答辩与现场系统演示 |
| Artifact Afterlife | 课程评分、复查与实验归档 |
| Reading Mode | balanced |
| Content Strategy | 在实验报告事实范围内重构叙事；保留关键代码、真实界面证据与测试结果，不扩充外部事实 |
| Design Style | instructional + soft-rounded；浅色、可信、工程化 |
| Formula Policy | text-only |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Created Date | 2026-07-21 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 左右 60px，上 48px，下 40px |
| Content Area | x=60–1220，y=48–680 |

## III. Visual Theme

### Theme Style

- **Mode**: instructional
- **Visual style**: soft-rounded
- **Theme**: 以浅灰蓝画布承载白色内容面，使用深海军蓝建立信息层级，以亮蓝和青绿色编码主流程与记忆
- **Tone**: 清晰、克制、可信，像一份可现场验证的工程答辩而非产品宣传

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | `#F4F7FB` | 全局画布与留白 |
| Secondary background | `#FFFFFF` | 截图底板、代码区与重点内容面 |
| Primary | `#132238` | 标题、关键节点与高对比正文 |
| Accent | `#176BFF` | 主流程、数字、重点结论 |
| Secondary accent | `#00A9A5` | 记忆、校验通过与持续性语义 |
| Body text | `#31435A` | 正文与辅助说明 |
| Muted text | `#6D7F95` | 标签、注释与页脚 |
| Border | `#D8E2EE` | 细分隔线与截图边框 |
| Warning | `#E67A19` | 初版缺口和风险提示 |

## IV. Typography System

### Font Plan

| Role | Chinese | English | Fallback tail |
| --- | --- | --- | --- |
| Title | Microsoft YaHei | Arial | sans-serif |
| Body | Microsoft YaHei | Arial | sans-serif |
| Code | Menlo | Menlo | Consolas, monospace |

- **Title stack**: `Microsoft YaHei, Arial, sans-serif`
- **Body stack**: `Microsoft YaHei, Arial, sans-serif`
- **Code stack**: `Menlo, Consolas, monospace`
- **Role rationale**: 中文标题与正文使用同一现代无衬线体系保证课堂投影可读；工具名、参数与代码使用等宽字体形成明确的工程证据层。

### Font Size Hierarchy

| Purpose | Size (px) |
| --- | ---: |
| Body | 18 |
| Title | 36 |
| Subtitle | 24 |
| Annotation | 14 |
| Cover title | 58 |
| Code | 16 |
| Hero number | 96 |

## V. Layout Principles

### Page Structure

- **Header area**: 内容页标题固定在 y=50–98；右上可放短标签，不放导航条。
- **Content area**: 从 y=118 开始；优先采用一个主构图，避免连续使用等权卡片网格。
- **Footer area**: 仅保留页码、项目短名或证据说明，y=674 附近，不与主体竞争。

### Spacing Specification

| Element | Current Project |
| --- | --- |
| Safe margin | 60px |
| Content block gap | 24–32px |
| Icon-text gap | 12px；本稿不使用图标库，仅用于编号节点 |

## VI. Icon Usage Specification

- **Library**: none；用圆形编号、短标签与等宽工具名代替图标

| Purpose | Icon Path | Page |
| --- | --- | --- |

## VII. Visualization Reference List

| Page | Template | Path | Summary-quote (verbatim) | Native-ready | Usage |
| --- | --- | --- | --- | --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Layout pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 02_toolchain_trace.png | 724×946 | 0.77 | P05 展示真实委派、工具调用、输入输出与执行顺序 | Product screenshot | `#3 Right-third image + left text body` | no-crop | user | Existing | 右侧完整呈现执行轨迹，左侧提炼六步闭环；截图内文字不得裁切 | embedded | local |
| 02_memory_hit_section.png | 724×196 | 3.69 | P08 证明新会话读取同一学习者的历史记录 | Product screenshot | `#19 Image floating in whitespace with thin frame and caption` | no-crop | user | Existing | 完整保留“累计 2 次学习记录”和历史目标文字 | embedded | local |
| 02_validated_path.png | 724×722 | 1.00 | P08 展示记忆参与后的机器学习三阶段路径 | Product screenshot | `#19 Image floating in whitespace with thin frame and caption` | no-crop | user | Existing | 与记忆命中截图并列，保留复用上次 Python 学习方法的任务 | embedded | local |

## IX. Content Outline

### Part 1: 为什么要整改

#### Slide 01 - Cover

- **Audience move**: 从只知道课程项目名称 → 立即知道本次整改的核心价值和验收证据
- **Layout**: typographic poster；左侧大标题，右侧以 Coordinator、子智能体、工具与记忆构成纵向运行轨迹
- **Title**: 普通规划器，升级为可审计的 DeepAgents 系统
- **Core message**: 这次整改把三个关键能力做成了可运行、可展示、可验证的系统行为。
- **Content**: 学习路径探索智能体；工具链 × 子智能体 × 跨会话记忆；`11 passed`；本地可重复演示。
- **Cover impact**: 用“升级后的运行轨迹”作为视觉钩子，以一条从 Coordinator 延伸到记忆写入的高对比路径代替普通标题页。

#### Slide 02 - Gap and target

- **Audience move**: 从可能把多类拆分误认为多智能体 → 能区分初版形式与整改后的真实能力
- **Layout**: 左侧初版缺口，右侧整改目标，中间用一条方向明确的迁移箭头连接
- **Title**: 整改不是改名：三个能力必须真实发生
- **Core message**: 只有框架委派、工具闭环和跨会话持久化都能被观察到，才构成这次项目升级。
- **Content**: 初版：普通 Python 类顺序调用、无 `task` 委派、无独立上下文、状态止于一次请求。整改后：真实 DeepAgents 子智能体、四工具闭环、SQLite 两层记忆、可审计事件轨迹。

### Part 2: 系统怎样工作

#### Slide 03 - Architecture

- **Audience move**: 从知道整改目标 → 建立 Coordinator、子智能体、工具和记忆之间的整体模型
- **Layout**: 中央 Coordinator 为主轴；左侧两个子智能体，右侧四个确定性工具；底部双层 SQLite 状态
- **Title**: Coordinator 只做高层协调，能力按边界下沉
- **Core message**: 主智能体负责顺序与整合，子智能体负责专业判断，工具负责确定性动作，记忆负责连续服务。
- **Content**: Coordinator → `recall_learner_memory` → `task(profile-analyst)` → `calculate_time_budget` → `task(path-planner)` → `validate_learning_path` → `remember_learning_session`；`conversation_id` 对应短期检查点，`learner_id` 对应跨会话长期记忆。
- **Visualization**: 原生 SVG 连接图；先画连接线，再画节点；所有箭头均避开标签。

#### Slide 04 - Agent assembly

- **Audience move**: 从理解架构 → 看见架构如何由真实 `create_deep_agent` 配置落地
- **Layout**: 左侧代码片段占 58%，右侧三条能力隔离说明占 42%
- **Title**: create_deep_agent 把角色、工具与状态组装成一个运行图
- **Core message**: 子智能体不是命名约定，而是带独立提示词、受限工具集和结构化输出的框架能力。
- **Content**: 代码展示 `model`、`tools`、`subagents`、`response_format`、`checkpointer`、`store` 六个关键参数；旁注：`profile-analyst` 只读记忆与算预算，`path-planner` 只做预算与路径校验，Coordinator 汇总 `AgentPlanOutput`。

#### Slide 05 - Toolchain trace

- **Audience move**: 从看见静态配置 → 能逐步复核一次真实规划如何执行
- **Layout**: 左侧六步闭环与审计边界，右侧完整工具链截图；选用 `#3 Right-third image + left text body`
- **Title**: 每一次规划都留下可复核的工具链轨迹
- **Core message**: 页面展示真实发生的委派、工具名、输入和输出，而不暴露模型私有思维链。
- **Content**: ①读记忆 ②生成公开决策摘要 ③画像诊断 ④计算预算 ⑤规划并校验 ⑥写回记忆；事件保留执行者、工具、输入摘要、输出摘要和耗时。
- **Images**: `02_toolchain_trace.png`，no-crop。

#### Slide 06 - Memory model

- **Audience move**: 从知道系统会记忆 → 能准确区分短期会话恢复、长期学习者记忆和幂等写入
- **Layout**: 上半部双通道状态图，下半部用例事实与幂等说明
- **Title**: 两层 SQLite 状态把“同一次对话”和“同一个学习者”分开
- **Core message**: `conversation_id` 保证同一会话可恢复且不重复写入，`learner_id` 让新会话继续使用历史目标与偏好。
- **Content**: `SqliteSaver`：短期检查点；`SqliteStore`：长期 profile/session；写入前检查 `conversation_id`，同一会话重试不会增加记忆计数。

### Part 3: 真实用例与证据

#### Slide 07 - First session

- **Audience move**: 从理解机制 → 看见第一次会话如何产生受预算约束的具体路径
- **Layout**: 左侧输入契约，右侧依次排列三阶段路径，底部显示 48h 总预算与记忆计数 1
- **Title**: 首次会话：48 小时预算生成三阶段 Python 路径
- **Core message**: 零基础、每周 6 小时、8 周和项目实践偏好共同决定路径，而不是只依赖目标名称。
- **Content**: 输入：8 周入门 Python、零基础、6 小时/周、项目实践。阶段 1 语法与调试基础；阶段 2 数据处理与模块化；阶段 3 Python 小项目。总预算 48 小时，完成后写入第 1 条长期记忆。

#### Slide 08 - Cross-session personalization

- **Audience move**: 从看见第一次规划 → 直观看到新会话如何把历史方法迁移到新领域
- **Layout**: 左侧记忆命中截图与三步解释，右侧完整三阶段机器学习路径截图；两张图均用细框 no-crop
- **Title**: 新会话不是重新开始：历史偏好进入机器学习路径
- **Core message**: 新的 `conversation_id` 命中同一 `learner_id` 的 Python 历史，并把“项目实践”方法迁移到机器学习计划。
- **Content**: 新输入：机器学习入门、有 Python 基础、4 小时/周、8 周、理论与练习结合。系统命中 1 次历史记录，累计记忆变为 2；阶段 1 明确加入“复用上次 8 周入门 Python 中已形成的学习方法”。
- **Images**: `02_memory_hit_section.png` 与 `02_validated_path.png`，均 no-crop。

#### Slide 09 - Verification

- **Audience move**: 从相信演示画面 → 通过自动化验证确认结构、API 与记忆行为可重复
- **Layout**: 左侧 `11 passed` 大数字，右侧沿一条竖向测试轨迹列出六类覆盖，底部单独标注第三方弃用警告
- **Title**: 11 项自动化测试覆盖结构、记忆和 API 边界
- **Core message**: 演示效果由测试约束支撑，不依赖一次偶然生成。
- **Content**: 子智能体与工具事件可见；两领域任务具体且不同；恰好三阶段；总小时不超预算；无效输入返回 422；不同会话命中长期记忆；同一会话写入幂等。唯一警告来自 FastAPI TestClient 的第三方弃用提示。

### Part 4: 结论

#### Slide 10 - Closing

- **Audience move**: 从逐项验收 → 形成对项目完成度、边界和后续扩展的整体判断
- **Layout**: 中央结论句，底部以三条并行支柱承载工具链、子智能体、跨会话记忆；右下给出后续扩展方向
- **Title**: 手册要求已经落到可运行、可追踪、可续接的系统里
- **Core message**: 真正的多智能体工程来自职责边界、最小工具权限、稳定输出契约与持久化状态的协同。
- **Content**: 工具链：确定性计算与校验；子智能体：独立上下文与受限工具；跨会话记忆：学习者连续服务。后续扩展：课程资料检索、学习打卡、记忆压缩、异步子智能体、LangSmith 评估数据集。
- **Closing impact**: 让观众带走“多智能体不是多几个类，而是可验证的职责、工具和状态边界”这一结论；用三条支柱汇聚到同一运行闭环完成收束。

## X. Speaker Notes Requirements

- **Filename**: match each SVG filename under `notes/`
- **Content**: 每页 45–70 秒中文口语讲稿；说明本页结论、证据和与下一页的转场。截图页指出可见字段；代码页解释边界，不逐行念代码。只使用实验报告与项目验证事实，不补写外部数据。
- **Total duration**: 8–10 分钟
- **Notes style**: conversational, precise, evidence-led
- **Presentation purpose**: instruct and report
