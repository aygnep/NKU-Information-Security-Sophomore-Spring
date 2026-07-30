"use client";

import { useEffect, useMemo, useState } from "react";
import Image from "next/image";

type SlideGuide = {
  no: number;
  title: string;
  duration: string;
  image: string;
  takeaway: string;
  plain: string;
  script: string;
  pointAt: string;
  transition: string;
  pitfall: string;
};

type Faq = {
  category: string;
  question: string;
  shortAnswer: string;
  detail: string;
  evidence: string;
};

const slides: SlideGuide[] = [
  {
    no: 1,
    title: "封面：先说清项目做了什么",
    duration: "35–45 秒",
    image: "/slides/01_cover.svg",
    takeaway: "这是一个把学习目标变成可执行路径，并能记住学习者历史的 DeepAgents 系统。",
    plain:
      "把系统想成一个“学习规划小组”：主智能体负责分工，两位子智能体分别看学情、排路径，工具负责算时间和检查，SQLite 负责记住过去。",
    script:
      "各位老师好，我的项目是“学习路径探索智能体”。用户只需要填写学习目标、当前基础、每周时间和学习偏好，系统就会生成一条受时间预算约束的三阶段路径。这次整改的重点不是增加几个 Agent 名字，而是让工具链、子智能体委派和跨会话记忆真实落到代码、页面轨迹和测试里。接下来我会按“为什么改、怎么设计、如何证明”三个部分介绍。",
    pointAt: "依次指向页面底部的“工具链、子智能体、跨会话记忆”三个标签。",
    transition: "先看初版为什么还不能算真正的 DeepAgents 多智能体系统。",
    pitfall: "不要说“它会替用户自动学会知识”；它做的是诊断、规划、校验和记忆。",
  },
  {
    no: 2,
    title: "初版缺口：解释为什么要整改",
    duration: "45–55 秒",
    image: "/slides/02_gap_and_target.svg",
    takeaway: "多写几个 Python 类，不等于真正的子智能体。",
    plain:
      "普通类像把工作拆成了几个函数；真正子智能体还要有独立任务、独立提示词、限制工具权限，并由框架的 task 工具委派。",
    script:
      "初版虽然有多个 Python 类，但仍然是普通代码按固定顺序调用，没有 DeepAgents 的 task 委派，也没有独立上下文和最小工具权限。所以这次整改把画像分析和路径规划注册成两个声明式子智能体，并把读记忆、算预算、校验和写记忆组成四工具闭环。验收重点从“有没有 Agent 这个名字”变成“委派、工具和状态是否真的发生并能被验证”。",
    pointAt: "先指左侧初版缺口，再指右侧整改目标；最后强调底部“能力真实发生”。",
    transition: "有了验收标准，下一页看这些角色在整体架构里怎样协作。",
    pitfall: "不要否定初版所有价值；准确说法是“初版能运行，但框架层编排证据不足”。",
  },
  {
    no: 3,
    title: "架构：用“班长带小组”讲清协作",
    duration: "50–60 秒",
    image: "/slides/03_architecture.svg",
    takeaway: "主智能体只协调，专业工作交给子智能体，确定性规则交给工具。",
    plain:
      "Coordinator 像班长；Profile Analyst 像学情老师；Path Planner 像课程设计老师；工具像计算器、质检员和记事本。",
    script:
      "系统从浏览器表单接收输入，经 FastAPI 进入 Coordinator。Coordinator 先读长期记忆，再通过 task 委派 profile-analyst 形成画像，然后委派 path-planner 生成三阶段路径。时间计算和路径校验交给确定性工具，最后把本次会话写回 SQLite。底层同时有 SqliteSaver 保存同一会话检查点，也有 SqliteStore 按学习者保存跨会话记忆。这样大模型负责需要语义判断的部分，工具负责必须稳定可重复的部分。",
    pointAt: "沿箭头从左到右讲一遍，再指向最底部两种 SQLite 状态。",
    transition: "这不是概念图，下一页直接看真实的组装入口。",
    pitfall: "不要说两个子智能体并行执行；当前流程是按顺序委派，异步并行属于后续扩展。",
  },
  {
    no: 4,
    title: "组装代码：证明是真实 create_deep_agent",
    duration: "50–60 秒",
    image: "/slides/04_agent_assembly.svg",
    takeaway: "模型、工具、子智能体、结构化输出和两层状态在同一个入口组装。",
    plain:
      "这一页不用逐行读代码，只要证明五件事：有 create_deep_agent、有两个 subagents、有四个 tools、有输出格式、有 store/checkpointer。",
    script:
      "这里是项目的真实组装入口 create_deep_agent。它一次接收模型、四个工具、两个子智能体、最终结构化输出、会话检查点和长期存储。profile-analyst 只能读取记忆和计算预算；path-planner 只能计算预算和校验路径。每个角色还有独立 system prompt 和 response format。Coordinator 只负责高层顺序与汇总，最后统一返回 AgentPlanOutput，所以职责、权限和输出边界都能从配置中直接审查。",
    pointAt: "依次圈出 create_deep_agent、subagents、tools、response_format、checkpointer/store。",
    transition: "静态配置只能证明“装上了”，下一页用轨迹证明“运行过”。",
    pitfall: "mock 模式不会执行真实模型；真实 create_deep_agent 入口位于 deepagents 模式，答辩时要主动区分。",
  },
  {
    no: 5,
    title: "工具链轨迹：证明每一步真实发生",
    duration: "55–65 秒",
    image: "/slides/05_toolchain_trace.svg",
    takeaway: "页面展示委派对象、工具名、输入输出摘要和耗时，形成可审计证据。",
    plain:
      "把这页理解成快递物流：不仅看到最后包裹，还能看到每一站经过谁、输入什么、输出什么。",
    script:
      "为了避免只展示最终答案，系统把一次规划拆成可审计事件：先读取记忆，形成公开决策摘要，再委派画像分析、计算预算、委派路径规划、校验路径，最后写回记忆。页面保留事件顺序、执行者、工具名、输入摘要、输出摘要和耗时。这里的“思考”不是模型隐藏思维链，而是面向审核者的决策依据，所以既清楚又不会泄露不应展示的私有推理。",
    pointAt: "在右侧截图中指 tool 名称、输入/输出和 actor；强调“validate_learning_path 校验通过”。",
    transition: "轨迹中读写了两种状态，下一页把两个 ID 的区别讲清楚。",
    pitfall: "不要说页面显示了模型完整思维链；应说“公开决策摘要与执行轨迹”。",
  },
  {
    no: 6,
    title: "两层记忆：区分 learner 与 conversation",
    duration: "55–65 秒",
    image: "/slides/06_memory_model.svg",
    takeaway: "conversation_id 管一次会话，learner_id 管同一个人跨会话的连续记忆。",
    plain:
      "conversation_id 像一次订单号；learner_id 像会员号。订单号用于恢复这一次，会员号用于下次还认得这个人。",
    script:
      "这里有两个容易混淆的标识。conversation_id 标识一次会话，传给 LangGraph thread_id，并作为 SqliteSaver 的短期检查点和幂等键；learner_id 标识同一学习者，决定 SqliteStore 中的长期命名空间。新会话只要 learner_id 不变，就能读到旧目标和偏好。写入前还会检查 conversation_id 是否已经存在，因此同一请求即使重试也只记一次，避免记忆计数被重复增加。",
    pointAt: "左手指 conversation_id 通道，右手指 learner_id 通道，最后指向幂等写入说明。",
    transition: "下面用两个连续会话验证这套记忆不是概念。",
    pitfall: "不要说 SQLite 会保存全部对话原文；长期记忆只保存目标、偏好、基础和少量会话摘要字段。",
  },
  {
    no: 7,
    title: "用例一：Python 首次会话",
    duration: "45–55 秒",
    image: "/slides/07_first_session.svg",
    takeaway: "6 小时/周 × 8 周 = 48 小时，并被分成三个可检查阶段。",
    plain:
      "第一次像给新学生建档：先算 48 小时，再安排基础、进阶、小项目，最后保存第一条记忆。",
    script:
      "第一个典型用例是零基础学习者在八周内入门 Python，每周六小时，偏好项目实践。预算工具得到四十八小时总预算，系统生成“语法与调试基础、数据处理与模块化、可演示的 Python 小项目”三个阶段。每个阶段都有小时、任务和检查点，三阶段总时长不超过预算。校验通过后，本次目标和偏好写入第一条长期记忆。",
    pointAt: "先指输入条件，再按三阶段从上到下指，最后指 48h 与记忆计数 1。",
    transition: "接着换一个新会话和新目标，看系统是否还认得同一个学习者。",
    pitfall: "不要把 48 小时说成模型猜的；它由 calculate_time_budget 确定性计算。",
  },
  {
    no: 8,
    title: "用例二：新会话命中历史",
    duration: "55–65 秒",
    image: "/slides/08_cross_session.svg",
    takeaway: "新 conversation、同 learner，系统把旧学习方法迁移到机器学习路径。",
    plain:
      "换了新聊天窗口，但会员号没变，所以系统知道这个人之前学过 Python、偏好项目实践。",
    script:
      "第二个用例把目标换成机器学习入门，也换了新的 conversation_id，但 learner_id 仍是 demo-student。系统先命中上次 Python 目标和项目实践偏好，再结合本次“有 Python 基础、每周四小时”的条件生成新路径。它不会直接复制旧计划，而是在数据与评估阶段加入复用上次学习方法的衔接任务。完成后记忆计数从一变为二，这就证明了跨会话连续性。",
    pointAt: "指左侧“命中 1 次历史记录”，再指右侧衔接任务，最后指记忆计数 2。",
    transition: "演示能说明现象，下一页用自动化测试说明它可以重复。",
    pitfall: "不要说系统理解了用户全部长期习惯；目前只复用有限的目标、偏好和基础字段。",
  },
  {
    no: 9,
    title: "测试：用 11 项约束支撑演示",
    duration: "45–55 秒",
    image: "/slides/09_verification.svg",
    takeaway: "测试覆盖编排、结构、API、跨会话记忆和幂等性。",
    plain:
      "演示是“看起来能用”，测试是“以后重复运行也要满足同样规则”。",
    script:
      "项目当前有十一项自动化测试，覆盖两个子智能体和工具事件是否可见、两个领域是否生成不同的具体任务、路径是否恰好三阶段、总小时是否不超预算、非法输入是否返回 422、不同会话是否命中长期记忆，以及同一会话重复写入是否幂等。当前结果是十一项全部通过。唯一警告来自 FastAPI TestClient 的第三方弃用提示，不影响本项目功能。",
    pointAt: "先指 11 passed 大数字，再按右侧测试类别向下扫一遍。",
    transition: "最后把本项目满足手册要求的三条核心能力收束起来。",
    pitfall: "不要说测试覆盖了所有真实模型质量；现有测试主要约束工程结构和稳定行为。",
  },
  {
    no: 10,
    title: "总结：三条能力形成闭环",
    duration: "35–45 秒",
    image: "/slides/10_closing.svg",
    takeaway: "工具链保证确定性，子智能体隔离职责，跨会话记忆提供连续服务。",
    plain:
      "最后不要继续堆技术名词，只重复一个结论：真正的多智能体要能验证职责、工具和状态边界。",
    script:
      "总结来说，这个项目已经把手册要求落到一个可运行、可追踪、可续接的系统里。工具链负责确定性计算和校验，子智能体负责独立的专业上下文与最小工具权限，跨会话记忆让一次性问答变成连续服务。它还提供 Web 页面、API、两个典型用例和十一项测试。后续可以补充课程资料检索、学习打卡、记忆压缩、异步子智能体和完整 LangSmith 评估。我的介绍完毕，谢谢各位老师。",
    pointAt: "依次指三条支柱，结尾停在中央结论句。",
    transition: "停顿，面向老师，进入提问环节。",
    pitfall: "不要把“后续扩展”说成已经实现，尤其是异步子智能体和完整 LangSmith 评估。",
  },
];

const faqs: Faq[] = [
  {
    category: "项目定位",
    question: "这个项目解决的实际问题是什么？",
    shortAnswer:
      "它把模糊的学习目标，转成受基础、时间与偏好约束的三阶段可执行路径。",
    detail:
      "普通对话模型可能直接给一份通用建议；本项目先形成学习者画像，再计算总预算、规划阶段、执行结构校验，并把目标与偏好写入长期记忆，下一次还能继续利用。",
    evidence: "表单输入、三阶段输出、预算工具、两个连续用例。",
  },
  {
    category: "手册要求",
    question: "它满足“至少两种 DeepAgents 编排原语”吗？",
    shortAnswer: "满足：工具链 + 子智能体委派，并额外实现了跨会话记忆。",
    detail:
      "两个声明式子智能体通过 DeepAgents 的 task 工具委派；四个自定义工具形成读记忆、算预算、校验、写记忆的闭环。Web 前端、FastAPI 和 SQLite 还满足了技术集成与实际复杂度要求。",
    evidence: "app/agents.py 的 create_deep_agent 配置与页面执行轨迹。",
  },
  {
    category: "子智能体",
    question: "为什么普通 Python 类不算真正的子智能体？",
    shortAnswer: "因为类拆分只有代码结构，没有框架层的委派、独立上下文和工具权限边界。",
    detail:
      "整改后每个 subagent 都有 name、description、system_prompt、受限 tools 和 response_format，主智能体通过 task 委派。这样角色边界可以被框架和测试直接验证。",
    evidence: "profile-analyst 与 path-planner 的声明式 subagents 配置。",
  },
  {
    category: "子智能体",
    question: "为什么需要两个子智能体，不能让一个模型一次生成吗？",
    shortAnswer: "拆分让画像诊断与路径规划各自聚焦，并能限制各自使用的工具。",
    detail:
      "单次大提示词也可能输出结果，但角色拆分更容易隔离上下文、控制权限、约束结构和定位错误。画像角色不负责写路径，规划角色也不直接管理长期记忆。",
    evidence: "两个子智能体拥有不同提示词、工具集和输出模型。",
  },
  {
    category: "子智能体",
    question: "子智能体是并行执行的吗？",
    shortAnswer: "当前不是，当前按“画像分析 → 路径规划”的依赖顺序执行。",
    detail:
      "规划需要使用画像和预算，因此顺序执行更符合数据依赖。异步子智能体或并行无依赖任务是手册加分项，也是后续扩展方向，不能把它说成现有功能。",
    evidence: "Coordinator 的系统提示和执行轨迹顺序。",
  },
  {
    category: "工具链",
    question: "四个工具分别做什么，为什么它们不是普通函数调用？",
    shortAnswer: "它们是注册给智能体可调用的确定性能力，并在轨迹中保留真实工具事件。",
    detail:
      "recall 读长期记忆，calculate 算总预算，validate 检查三阶段结构和时长，remember 持久化本次会话。真实模式中它们用 @tool 注册并传入 create_deep_agent，模型通过工具协议调用。",
    evidence: "工具名、输入输出摘要与 app/agents.py 中的 @tool 定义。",
  },
  {
    category: "工具链",
    question: "如何证明工具真的被调用，而不是页面写死的？",
    shortAnswer: "响应中的 events 来源于运行时记录，测试还断言了工具名和子智能体事件。",
    detail:
      "页面不只是显示最终路径，还显示事件序号、actor、tool_name、输入和输出摘要。测试检查 trace 中存在 task(profile-analyst)、task(path-planner) 和 validate_learning_path；真实模式测试还捕获 create_deep_agent 的四工具参数。",
    evidence: "页面 Execution trace、test_agents.py、test_deepagents_runtime.py。",
  },
  {
    category: "工具链",
    question: "如果模型生成的路径不合法怎么办？",
    shortAnswer: "先用 Pydantic 解析，再由校验工具检查；错误会以可读信息返回修正。",
    detail:
      "校验范围包括恰好三个阶段、每阶段有任务和检查点、小时为正数、总小时不超预算。mock 路径若失败会重规划一次；真实工具把 JSON 结构错误或规则错误返回给规划子智能体。",
    evidence: "schemas.py、validator.py、validate_learning_path 工具。",
  },
  {
    category: "记忆",
    question: "learner_id 和 conversation_id 有什么区别？",
    shortAnswer: "learner_id 表示同一个人；conversation_id 表示这个人的某一次会话。",
    detail:
      "learner_id 决定 LangGraph Store 的长期命名空间，因此新会话也能读到旧目标与偏好。conversation_id 同时用作 thread_id、会话检查点标识和幂等写入键。",
    evidence: "memory.py 的 namespace 与 deepagents invoke 的 thread_id。",
  },
  {
    category: "记忆",
    question: "跨会话记忆是怎么持久化的？重启还在吗？",
    shortAnswer: "使用磁盘上的 SQLite Store，不是进程内变量，因此正常重启后仍可读取。",
    detail:
      "LearnerMemoryRepository 将 profile 与 session 记录写入 learning_memory.sqlite。只要数据库文件未删除、路径未改变，同一 learner_id 在新的 conversation_id 中仍能命中。",
    evidence: "data/learning_memory.sqlite 与 LangGraph SqliteStore。",
  },
  {
    category: "记忆",
    question: "为什么同一会话重复提交不会把记忆写两次？",
    shortAnswer: "写入前先按 learner_id + conversation_id 查询 session 记录，已存在就直接返回。",
    detail:
      "这叫幂等性。它用于处理用户重复点击、网络重试，或者模型工具调用与最终兜底写入同时发生的情况，避免 conversation_count 虚增。",
    evidence: "memory.py 的 remember 方法与幂等测试。",
  },
  {
    category: "记忆",
    question: "长期记忆会不会无限增长或泄露隐私？",
    shortAnswer: "当前只保存必要字段，目标和偏好各保留最近 5 个；但删除、脱敏和权限控制仍可继续完善。",
    detail:
      "项目没有保存隐藏思维链，也没有把全部聊天原文写入长期记忆。现阶段适合本机课程演示；若用于真实用户，还应加入明确授权、删除接口、字段加密与保留周期。",
    evidence: "memory.py 的 goals[-5:]、preferences[-5:] 和 observability.py。",
  },
  {
    category: "运行模式",
    question: "mock 模式算不算真实 DeepAgents？",
    shortAnswer: "不算真实模型调用；它是离线稳定演示工作流，真实框架运行在 deepagents 模式。",
    detail:
      "答辩时应主动说明：mock 使用本地 ProfileAnalyst 和 PathPlanner 复现相同的职责、工具轨迹和记忆行为；deepagents 模式才会调用 create_deep_agent、task 与模型 API。两种模式共享数据结构、校验和记忆。",
    evidence: "Coordinator 的 mode 分支与 test_deepagents_runtime.py。",
  },
  {
    category: "运行模式",
    question: "为什么要保留 mock 模式？",
    shortAnswer: "为了在课堂网络或 API 不稳定时仍能重复演示工程闭环。",
    detail:
      "mock 不是用来冒充真实模型，而是可重复的演示替身。它让页面、API、校验、记忆和轨迹无需外部网络也能验证；有密钥时再切换 deepagents 模式验证真实模型编排。",
    evidence: "README 的双模式说明与测试默认配置。",
  },
  {
    category: "可观测性",
    question: "为什么不直接展示模型完整思维链？",
    shortAnswer: "项目展示可审核的决策依据和工具事实，不保存也不暴露私有思维链。",
    detail:
      "完整隐藏推理不稳定，也不适合作为工程接口。更可靠的做法是记录“为什么选择这个步骤”的公开摘要，以及实际发生的委派、工具输入输出和耗时。",
    evidence: "decision_summary、ExecutionEvent 与 observability.py。",
  },
  {
    category: "测试",
    question: "11 个测试具体证明了什么，没证明什么？",
    shortAnswer: "证明结构、API、记忆和编排契约可重复；不等于证明所有模型输出质量都完美。",
    detail:
      "测试覆盖两类用例、三阶段预算、422 输入边界、子智能体/工具轨迹、跨会话命中、幂等写入和真实组装参数。真实模型的语言质量、费用和长时间稳定性还需要评估数据集与线上追踪。",
    evidence: "tests/ 下 5 个测试文件，当前 11 passed。",
  },
  {
    category: "手册要求",
    question: "为什么没有把 Skill 或文件后端也加进来？",
    shortAnswer: "开放项目要求至少体现两种编排原语，本项目已选择工具链 + 子智能体，并非所有能力都必须使用。",
    detail:
      "设计应围绕实际需求。学习路径场景更需要诊断、规划、校验和跨会话记忆；强行加入文件后端或 Skill 会增加复杂度但不一定增加价值。它们可以作为资料检索扩展。",
    evidence: "手册第 3 节的“至少体现以下能力之一”。",
  },
  {
    category: "手册要求",
    question: "LangSmith 是必需的吗？目前完成到什么程度？",
    shortAnswer: "它在功能要求中是可选加分项，但手册交付说明又提到响应时间截图，属于答辩风险点。",
    detail:
      "项目已支持通过环境变量开启 LangSmith，本地事件也记录耗时；当前核心功能不依赖 LangSmith。若老师按“截图（含 LangSmith 响应时间）”严格验收，应在配置 API 后补一张真实 trace 与响应时间截图。不要声称已经完成完整线上评估。",
    evidence: "README 的 LangSmith 配置；手册第 4 节加分项与第 6 节交付说明。",
  },
  {
    category: "边界与改进",
    question: "这个项目目前最大的不足是什么？",
    shortAnswer: "真实模型效果评估、记忆治理和并行能力还不完整。",
    detail:
      "当前重点是工程闭环。后续可以增加固定评估集、LangSmith 追踪、记忆删除与压缩、资料检索、学习进度更新，以及对无依赖任务的异步子智能体。",
    evidence: "PPT 第 10 页的后续扩展方向。",
  },
];

const glossary = [
  ["DeepAgents", "用来组装主智能体、子智能体、工具与状态的框架。"],
  ["Coordinator", "协调智能体，负责分工、顺序控制和结果汇总。"],
  ["Subagent", "被主智能体委派的专门角色，有独立提示词、上下文和工具权限。"],
  ["Tool", "智能体可调用的确定性能力，例如计算、校验和数据库读写。"],
  ["task", "DeepAgents 用来把任务委派给指定子智能体的工具。"],
  ["Pydantic", "把输入输出限制成固定字段和类型，像一张必须按格式填写的表。"],
  ["FastAPI", "连接浏览器与 Python 智能体的 Web/API 服务。"],
  ["SQLite", "保存在本机文件中的轻量数据库。"],
  ["SqliteSaver", "按 conversation_id 保存同一次会话的检查点。"],
  ["SqliteStore", "按 learner_id 保存跨会话长期记忆。"],
  ["幂等", "同一个操作重复执行，结果不会被重复累计。"],
  ["Mock", "不调用外部模型的离线演示替身，用于稳定复现流程。"],
];

const compliance = [
  ["至少两种编排原语", "已满足", "工具链 + 两个 task 子智能体"],
  ["实际复杂需求", "已满足", "多步规划 + 跨会话记忆"],
  ["技术集成", "已满足", "FastAPI Web + SQLite"],
  ["完整输入/处理/输出", "已满足", "表单 → 编排 → 三阶段路径"],
  ["至少两个典型用例", "已满足", "Python 首次会话 + ML 新会话"],
  ["项目报告与 README", "已满足", "需求、设计、代码、测试、心得齐全"],
  ["敏感信息管理", "已满足", ".env 管理，代码无硬编码密钥"],
  ["Web 界面或 API", "加分项已完成", "网页、POST 路径 API、GET 记忆 API"],
  ["LangSmith 详细追踪", "可补强", "已预留配置；最终提交建议补真实截图"],
  ["异步/并行子智能体", "未实现", "属于可选加分项，不影响核心验收"],
];

function formatTime(seconds: number) {
  const minutes = Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0");
  const rest = (seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${rest}`;
}

export default function Home() {
  const [elapsed, setElapsed] = useState(0);
  const [running, setRunning] = useState(false);
  const [currentSlide, setCurrentSlide] = useState(1);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("全部");

  useEffect(() => {
    if (!running) return;
    const timer = window.setInterval(() => setElapsed((value) => value + 1), 1000);
    return () => window.clearInterval(timer);
  }, [running]);

  useEffect(() => {
    const sections = Array.from(document.querySelectorAll<HTMLElement>("[data-slide]"));
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
        if (visible) setCurrentSlide(Number((visible.target as HTMLElement).dataset.slide));
      },
      { rootMargin: "-24% 0px -58% 0px", threshold: [0.05, 0.3, 0.6] },
    );
    sections.forEach((section) => observer.observe(section));
    return () => observer.disconnect();
  }, []);

  const categories = useMemo(
    () => ["全部", ...Array.from(new Set(faqs.map((item) => item.category)))],
    [],
  );

  const filteredFaqs = useMemo(() => {
    const keyword = query.trim().toLowerCase();
    return faqs.filter((item) => {
      const categoryMatch = category === "全部" || item.category === category;
      const keywordMatch =
        !keyword ||
        `${item.question}${item.shortAnswer}${item.detail}${item.evidence}`
          .toLowerCase()
          .includes(keyword);
      return categoryMatch && keywordMatch;
    });
  }, [category, query]);

  return (
    <main>
      <div className="progress-line" aria-hidden="true">
        <span style={{ width: `${currentSlide * 10}%` }} />
      </div>

      <header className="topbar">
        <a className="brand" href="#top" aria-label="回到顶部">
          <span className="brand-mark">答</span>
          <span>
            <b>智能体答辩手册</b>
            <small>纯小白 · 跟着 PPT 讲</small>
          </span>
        </a>
        <nav aria-label="页面导航">
          <a href="#slides">逐页讲稿</a>
          <a href="#demo">现场演示</a>
          <a href="#questions">老师提问</a>
          <a href="#checklist">验收对照</a>
        </nav>
        <div className={`timer ${elapsed > 600 ? "timer-over" : ""}`}>
          <span className="timer-label">答辩计时</span>
          <b>{formatTime(elapsed)}</b>
          <button type="button" onClick={() => setRunning((value) => !value)}>
            {running ? "暂停" : elapsed ? "继续" : "开始"}
          </button>
          <button
            type="button"
            className="quiet-button"
            onClick={() => {
              setRunning(false);
              setElapsed(0);
            }}
          >
            归零
          </button>
        </div>
      </header>

      <section className="hero" id="top">
        <div className="hero-copy">
          <p className="eyebrow">8–10 分钟课程答辩 · 本地 HTML 讲义</p>
          <h1>
            不懂 DeepAgents，
            <br />
            也能把这个项目讲明白
          </h1>
          <p className="hero-intro">
            按 PPT 页序准备了可直接照着说的讲稿、指屏提示、转场句和防踩坑提醒。
            先记住一句话：这是一个会分工、会用工具、会记住学习者的学习路径规划系统。
          </p>
          <div className="hero-actions">
            <a className="primary-action" href="#quick-start">
              先背 30 秒介绍
            </a>
            <a className="secondary-action" href="#slides">
              从第 1 页开始练
            </a>
            <button type="button" className="secondary-action" onClick={() => window.print()}>
              打印 / 存 PDF
            </button>
          </div>
        </div>
        <aside className="hero-facts" aria-label="项目速记">
          <p className="section-label">上台前只记这 6 个数</p>
          <div className="fact-grid">
            <div>
              <strong>2</strong>
              <span>个子智能体</span>
            </div>
            <div>
              <strong>4</strong>
              <span>个自定义工具</span>
            </div>
            <div>
              <strong>2</strong>
              <span>层 SQLite 状态</span>
            </div>
            <div>
              <strong>10</strong>
              <span>页答辩 PPT</span>
            </div>
            <div>
              <strong>11</strong>
              <span>项测试通过</span>
            </div>
            <div>
              <strong>8765</strong>
              <span>现场演示端口</span>
            </div>
          </div>
          <p className="fact-note">
            核心链路：读记忆 → 画像诊断 → 算预算 → 路径规划 → 校验 → 写记忆
          </p>
        </aside>
      </section>

      <section className="content-section quick-start" id="quick-start">
        <div className="section-heading">
          <p className="section-label">开场救急</p>
          <h2>如果只给 30 秒，就说这一段</h2>
        </div>
        <blockquote>
          “我的项目是一个基于 DeepAgents 的学习路径探索智能体。主智能体负责协调，
          两个子智能体分别负责学习者画像和三阶段路径规划，四个工具负责读取记忆、计算预算、
          校验路径和写回记忆。系统用 learner_id 实现跨会话记忆，用 conversation_id
          管理单次会话状态，并通过网页轨迹和 11 项自动化测试证明这些能力真实发生。”
        </blockquote>
        <div className="mental-model">
          <div>
            <span className="model-index">01</span>
            <b>主智能体 = 班长</b>
            <p>不包办所有工作，负责判断顺序、委派任务和整合结果。</p>
          </div>
          <div>
            <span className="model-index">02</span>
            <b>子智能体 = 两位专员</b>
            <p>一位看学习者情况，一位排学习路径，各自只能使用需要的工具。</p>
          </div>
          <div>
            <span className="model-index">03</span>
            <b>工具 = 计算器 + 质检员</b>
            <p>时间预算和规则校验不让模型猜，交给确定性代码处理。</p>
          </div>
          <div>
            <span className="model-index">04</span>
            <b>记忆 = 会员档案</b>
            <p>换了新会话，只要 learner_id 不变，仍能认出同一个学习者。</p>
          </div>
        </div>
        <div className="truth-note">
          <b>必须诚实区分：</b>
          默认 mock 是无网络演示模式；真实模型、create_deep_agent 和 task
          委派发生在 deepagents 模式。mock 用于稳定复现同一工程流程，不能冒充真实模型调用。
        </div>
      </section>

      <section className="content-section slides-section" id="slides">
        <div className="section-heading split-heading">
          <div>
            <p className="section-label">PPT 陪讲</p>
            <h2>10 页逐页讲稿</h2>
            <p>每页控制在 35–65 秒。先说结论，再指证据，最后用转场句进入下一页。</p>
          </div>
          <div className="slide-position">
            当前阅读 <b>{String(currentSlide).padStart(2, "0")}</b> / 10
          </div>
        </div>

        <div className="slide-layout">
          <aside className="slide-nav" aria-label="PPT 页码导航">
            <p>快速跳页</p>
            {slides.map((slide) => (
              <a
                key={slide.no}
                href={`#slide-${slide.no}`}
                className={currentSlide === slide.no ? "active" : ""}
              >
                <span>{String(slide.no).padStart(2, "0")}</span>
                {slide.title.split("：")[0]}
              </a>
            ))}
          </aside>

          <div className="slide-guides">
            {slides.map((slide) => (
              <article
                className="slide-guide"
                id={`slide-${slide.no}`}
                data-slide={slide.no}
                key={slide.no}
              >
                <div className="slide-preview">
                  <div className="slide-meta">
                    <span>SLIDE {String(slide.no).padStart(2, "0")}</span>
                    <span>{slide.duration}</span>
                  </div>
                  <Image
                    src={slide.image}
                    alt={`PPT 第 ${slide.no} 页预览：${slide.title}`}
                    width={1280}
                    height={720}
                    priority={slide.no <= 2}
                    unoptimized
                  />
                  <p className="takeaway">
                    <b>本页只讲一个结论</b>
                    {slide.takeaway}
                  </p>
                </div>

                <div className="slide-coaching">
                  <h3>{slide.title}</h3>
                  <div className="plain-explain">
                    <span>小白理解</span>
                    <p>{slide.plain}</p>
                  </div>
                  <details open>
                    <summary>推荐讲稿（可直接照读）</summary>
                    <p className="script">{slide.script}</p>
                  </details>
                  <div className="cue-grid">
                    <div>
                      <b>演示时指哪里</b>
                      <p>{slide.pointAt}</p>
                    </div>
                    <div>
                      <b>转场句</b>
                      <p>{slide.transition}</p>
                    </div>
                  </div>
                  <div className="pitfall">
                    <b>容易说错</b>
                    <span>{slide.pitfall}</span>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="content-section demo-section" id="demo">
        <div className="section-heading">
          <p className="section-label">现场演示 · 约 2 分钟</p>
          <h2>严格按这个顺序操作</h2>
          <p>演示重点不是慢慢阅读结果，而是让老师看到工具链、两个子智能体和跨会话记忆。</p>
        </div>

        <div className="demo-warning">
          <b>演示前 5 分钟：</b>
          双击桌面的“启动学习路径智能体.command”，确认浏览器打开
          <code>http://127.0.0.1:8765</code>。不要临场安装依赖，不要删除 data 目录。
        </div>

        <div className="demo-steps">
          <article>
            <span className="step-number">01</span>
            <div>
              <h3>跑第一次 Python 会话</h3>
              <p>
                点击“用例 1 · Python”。确认 learner ID 是 <code>demo-student</code>，
                conversation ID 是一个新值，然后点击“生成路径并查看轨迹”。
              </p>
              <b className="say-line">
                现场说：“第一次还没有历史，系统先算出 48 小时预算，再生成并校验三个阶段。”
              </b>
            </div>
          </article>
          <article>
            <span className="step-number">02</span>
            <div>
              <h3>先指轨迹，再指结果</h3>
              <p>
                在结果区找到 <code>task(profile-analyst)</code>、
                <code>calculate_time_budget</code>、<code>task(path-planner)</code>、
                <code>validate_learning_path</code> 和 <code>remember_learning_session</code>。
              </p>
              <b className="say-line">
                现场说：“这里能看到执行者、工具名和输入输出摘要，所以不是只展示最后答案。”
              </b>
            </div>
          </article>
          <article>
            <span className="step-number">03</span>
            <div>
              <h3>换新会话，不换学习者</h3>
              <p>
                点击“用例 2 · 机器学习”。按钮会自动产生新的 conversation ID，
                但 learner ID 保持 <code>demo-student</code>，再生成一次。
              </p>
              <b className="say-line">
                现场说：“换 conversation 表示新会话，不换 learner 表示还是同一个人。”
              </b>
            </div>
          </article>
          <article>
            <span className="step-number">04</span>
            <div>
              <h3>用两个证据收尾</h3>
              <p>
                指出“命中历史记忆”和机器学习第一阶段里的“复用上次 Python 学习方法”，
                再指出记忆计数从 1 变成 2。
              </p>
              <b className="say-line">
                现场说：“它没有复制旧路径，而是把旧学习方法迁移进了新目标。”
              </b>
            </div>
          </article>
        </div>

        <details className="fallback-plan">
          <summary>如果现场服务或网络出问题，怎么救场？</summary>
          <div>
            <p>
              <b>浏览器打不开：</b>确认启动器终端没有报错，手动访问
              <code>http://127.0.0.1:8765</code>；若端口已有服务，启动器会直接打开现有页面。
            </p>
            <p>
              <b>真实模型失败：</b>说明 deepagents 模式依赖模型 API，切回 mock
              做离线演示，并主动强调 mock 与真实模式的边界。
            </p>
            <p>
              <b>来不及演示：</b>直接展示 PPT 第 5、7、8、9 页，它们分别保留工具轨迹、
              两个连续会话和测试证据。
            </p>
          </div>
        </details>
      </section>

      <section className="content-section questions-section" id="questions">
        <div className="section-heading">
          <p className="section-label">老师高频追问</p>
          <h2>先答一句，再按证据展开</h2>
          <p>搜索关键词，例如“mock”“记忆”“LangSmith”“工具”。点击问题展开完整回答。</p>
        </div>

        <div className="faq-tools">
          <label>
            <span className="sr-only">搜索问题</span>
            <input
              type="search"
              placeholder="搜索问题或关键词…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
          </label>
          <div className="category-tabs" aria-label="问题分类">
            {categories.map((item) => (
              <button
                type="button"
                key={item}
                className={category === item ? "active" : ""}
                onClick={() => setCategory(item)}
              >
                {item}
              </button>
            ))}
          </div>
        </div>

        <div className="faq-list">
          {filteredFaqs.map((item, index) => (
            <details key={item.question}>
              <summary>
                <span className="faq-number">{String(index + 1).padStart(2, "0")}</span>
                <span>
                  <small>{item.category}</small>
                  {item.question}
                </span>
              </summary>
              <div className="faq-answer">
                <p className="short-answer">
                  <b>先说这一句：</b>
                  {item.shortAnswer}
                </p>
                <p>{item.detail}</p>
                <p className="evidence-line">
                  <b>可指的证据：</b>
                  {item.evidence}
                </p>
              </div>
            </details>
          ))}
          {!filteredFaqs.length && <p className="empty-state">没有匹配问题，换一个关键词试试。</p>}
        </div>
      </section>

      <section className="content-section glossary-section" id="glossary">
        <div className="section-heading">
          <p className="section-label">术语翻译</p>
          <h2>老师说到这些词，不要慌</h2>
        </div>
        <div className="glossary-grid">
          {glossary.map(([term, meaning]) => (
            <div key={term}>
              <b>{term}</b>
              <p>{meaning}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="content-section checklist-section" id="checklist">
        <div className="section-heading">
          <p className="section-label">结合实训手册核对</p>
          <h2>满足项、加分项与风险点</h2>
          <p>这张表适合老师问“你具体符合了哪些要求”时直接回答。</p>
        </div>
        <div className="compliance-table" role="table" aria-label="实训手册符合情况">
          <div className="table-row table-head" role="row">
            <span role="columnheader">手册要求</span>
            <span role="columnheader">结论</span>
            <span role="columnheader">项目证据</span>
          </div>
          {compliance.map(([requirement, status, evidence]) => (
            <div className="table-row" role="row" key={requirement}>
              <b role="cell">{requirement}</b>
              <span
                role="cell"
                className={
                  status === "未实现" || status === "可补强" ? "status-attention" : "status-ok"
                }
              >
                {status}
              </span>
              <span role="cell">{evidence}</span>
            </div>
          ))}
        </div>
        <div className="risk-card">
          <div>
            <span className="risk-label">答辩风险提示</span>
            <h3>LangSmith 的手册表述前后略有张力</h3>
          </div>
          <p>
            “可选加分项”把 LangSmith 列为可选，但“交付形式”又写了截图需含 LangSmith
            响应时间。最稳妥的回答是：核心功能不依赖 LangSmith，项目已预留配置且本地记录事件耗时；
            如果老师按交付项严格要求，将在配置 API 后补真实 trace 截图。不要把本地耗时说成
            LangSmith 截图。
          </p>
        </div>
      </section>

      <section className="content-section final-check">
        <div className="section-heading">
          <p className="section-label">上台前最后 60 秒</p>
          <h2>只检查这 8 件事</h2>
        </div>
        <ol>
          <li>桌面启动脚本能打开 8765 端口。</li>
          <li>PPT 最终版能正常放映，讲者备注可见。</li>
          <li>能完整说出 30 秒项目介绍。</li>
          <li>记住 2 个子智能体和 4 个工具的名字。</li>
          <li>能用“会员号/订单号”解释两个 ID。</li>
          <li>主动说明 mock 与 deepagents 的边界。</li>
          <li>不要说已实现异步并行或完整 LangSmith 评估。</li>
          <li>演示后先停顿，再说“老师请提问”。</li>
        </ol>
      </section>

      <footer>
        <div>
          <b>智能体设计与实现 · 答辩手册</b>
          <p>内容已按项目源码、测试、PPT 讲稿与《智能体设计与实现》手册交叉核对。</p>
        </div>
        <div className="reference-links">
          <a href="/references/project-readme.md">项目 README</a>
          <a href="/references/实验说明.md">实验报告</a>
          <a href="/references/智能体设计与实现手册.md">实训手册摘录</a>
          <a href="/references/PPT逐页讲稿.md">PPT 原讲稿</a>
        </div>
      </footer>
    </main>
  );
}
