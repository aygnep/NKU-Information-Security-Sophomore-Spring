from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path("/Users/peng/大二下/开源软件")
OUT = ROOT / "final" / "开源软件与安全结课报告-待补充个人信息.docx"
PR_IMG = ROOT / "final" / "extracted" / "pr-on-aigc.png"
ISSUE_IMG = ROOT / "贡献" / "issue.png"


def set_run_font(run, size=12, bold=False, color=None, name="宋体"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def paragraph(doc, text="", style=None, align=None, first_line=True):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = 1.5
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    if first_line:
        fmt.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    set_run_font(run)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    set_run_font(run, size=16 if level == 1 else 14, bold=True)
    return p


def add_field(paragraph, instr):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_begin, instr_text, fld_sep, fld_end])


def style_doc(doc):
    sec = doc.sections[0]
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(3.0)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for name, size in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)]:
        st = doc.styles[name]
        st.font.name = "宋体"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(0)


def add_cover(doc):
    for _ in range(2):
        paragraph(doc, "", first_line=False)
    p = paragraph(doc, "开源软件与安全", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
    set_run_font(p.runs[0], size=22, bold=True)
    for _ in range(2):
        paragraph(doc, "", first_line=False)
    for ch in ["结", "课", "报", "告"]:
        p = paragraph(doc, ch, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
        set_run_font(p.runs[0], size=26, bold=True)
    for _ in range(3):
        paragraph(doc, "", first_line=False)
    for label in ["学    院      （请补充）", "学    号      （请补充）", "姓    名      （请补充）"]:
        p = paragraph(doc, label, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
        set_run_font(p.runs[0], size=14)
    for _ in range(2):
        paragraph(doc, "", first_line=False)
    p = paragraph(doc, "2026年 6月", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
    set_run_font(p.runs[0], size=14)
    doc.add_page_break()


def add_toc(doc):
    p = paragraph(doc, "目录", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
    set_run_font(p.runs[0], size=16, bold=True)
    entries = [
        ("一、课程学习总结", "3"),
        ("二、开源项目资料学习经历", "5"),
        ("三、开源贡献一：aigc_services AI agent worker", "5"),
        ("四、开源贡献二：helloworld Android 修复与 AI API 接入", "7"),
        ("五、开源贡献三：Fixseek 项目与社区推广", "7"),
        ("六、总结与反思", "9"),
        ("七、待补充材料清单与完善建议", "9"),
    ]
    for title, page in entries:
        p = paragraph(doc, f"{title}\t{page}", first_line=False)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(14.5))
    doc.add_page_break()


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(item)
        set_run_font(run)


def add_caption(doc, text):
    p = paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False)
    set_run_font(p.runs[0], size=10, bold=False)


def add_table(doc, rows, widths):
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, text in enumerate(rows[0]):
        hdr[i].text = text
    for row in rows[1:]:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths[i])
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, size=10.5, bold=row is table.rows[0])
    return table


def main():
    doc = Document()
    style_doc(doc)
    add_cover(doc)
    add_toc(doc)

    heading(doc, "一、课程学习总结")
    paragraph(doc, "《开源软件与安全》这门课让我把“使用开源软件”的经验推进到“理解、参与并负责任地维护开源软件”的层面。过去我更多把 GitHub 当作代码下载入口；课程学习之后，我开始把开源项目看作由许可证、社区规范、供应链依赖、协作流程和安全治理共同构成的软件生态。")
    heading(doc, "1.1 对专业技能的直接收益", 2)
    paragraph(doc, "在开源协作章节中，版本控制、分支管理、issue 讨论和 pull request 审查流程对我的工程能力提升最明显。通过实践，我理解了为什么贡献不能只提交“能跑”的代码，还要说明动机、影响范围、测试方式和回滚风险。")
    paragraph(doc, "在开源安全相关内容中，依赖风险、许可证合规、敏感信息保护和最小权限原则给我留下了较深印象。以 AI 服务接入为例，API key、模型调用配置、超时重试和失败回调都可能成为安全与稳定性问题。课程让我在写功能时更主动地考虑边界条件，而不是把安全当作最后补上的检查项。")
    heading(doc, "1.2 构建和维护开源软件能力的提升", 2)
    add_bullets(doc, [
        "需求拆解能力：能够把一个较大的功能拆成 prompt 构建、模型客户端、runner 主循环、后端回调、文档说明和测试验证等模块。",
        "协作表达能力：在 PR 描述中说明“做了什么、改了哪些文件、如何验证”，降低维护者理解成本。",
        "维护意识：通过 .env.example、README、api.md 和契约文档，把功能使用方式沉淀下来，避免只有提交者本人能运行。",
        "安全意识：对外部模型调用、环境变量、网络权限、失败回调和未知代码执行风险有了更具体的判断标准。",
    ])
    heading(doc, "1.3 对课程后续改进的建议", 2)
    paragraph(doc, "建议课程后续可以增加一次“从 issue 到 PR 合并”的课堂演练：给出一个真实但规模可控的开源仓库，让同学完成 issue 定位、分支开发、PR 描述、review 回复和最终复盘。这样能把开源协作、安全规范和工程表达串成完整闭环。")

    heading(doc, "二、开源项目资料学习经历")
    paragraph(doc, "本学期我主要围绕 GitHub 工作流、AI 服务工程化和开源工具发布三个方向学习资料。学习对象包括 GitHub issue/PR 协作页面、项目 README、API 对接文档、AI worker 运行说明，以及开源项目的贡献记录。")
    add_table(doc, [
        ["学习对象", "学习内容", "获得的收益"],
        ["GitHub PR/issue 流程", "阅读 PR 描述、文件变更、review、合并记录和 issue 模板", "理解开源协作中的证据链表达，学会把代码改动写成维护者可审查的材料"],
        ["AI 服务对接资料", "学习任务领取、心跳、成功/失败回调、mock/real 模式切换", "掌握异步任务处理和模型服务接入的基本工程结构"],
        ["Fixseek 开源工具", "围绕错误日志搜索、GitHub real search、README 元数据提取、安全风险提示设计 CLI", "理解开源工具不仅要能解决问题，还要降低误用和供应链风险"],
    ], [4.0, 5.0, 6.0])

    heading(doc, "三、开源贡献一：aigc_services AI agent worker")
    paragraph(doc, "主要贡献是向 moonClll/aigc_services 提交并合并 PR #2：Feature/add agent worker。该 PR 创建于 2026-04-26，合并于 2026-05-07，状态为 MERGED。")
    if PR_IMG.exists():
        doc.add_picture(str(PR_IMG), width=Cm(15.0))
        add_caption(doc, "图 1  PR #2 合并页面及贡献说明截图")
    heading(doc, "3.1 贡献背景与目标", 2)
    paragraph(doc, "原项目需要把用户问题交给 AI 生成学习路径，但仅有前后端接口还不足以形成完整闭环。我补充了 agent worker，使系统能够从后端领取任务，构建 prompt，调用模型或 mock 输出，并把结果回写到后端。")
    heading(doc, "3.2 代码实现与开发思路", 2)
    add_bullets(doc, [
        "scripts/agent_worker.py：定义 SYSTEM_PROMPT、LEARNING_PATH_SCHEMA、NODE_TYPE_GUIDE、BASE_POLICY 和 FEEDBACK_POLICY，统一学习路径生成约束。",
        "scripts/llm_client.py：支持 mock 与 vivo real 两种模式，便于本地联调和真实模型调用分离。",
        "scripts/runner.py：实现 claim、heartbeat、LLM 调用、成功回调和失败回调，避免任务长时间卡在 running。",
        "scripts/runner_mock_flow_smoke_test.py：加入端到端 mock 冒烟测试，验证提交问题后前端能够轮询到 answer_ready=true。",
        "README.md、api.md、AI_CONTRACT.md、.env.example：补充运行方式、接口样例、后端对接契约和环境变量说明。",
    ])
    paragraph(doc, "这次实现的关键不是单次调用模型，而是把 AI 调用放进可靠的任务生命周期：任务被领取后要持续心跳；成功时写回 learning_path；超时、限流、非法 JSON 或上游错误时要显式失败回调。这样后端和前端都能获得明确状态，系统可维护性更好。")
    heading(doc, "3.3 PR 过程与沟通结果", 2)
    paragraph(doc, "PR 初始描述先聚焦 prompt builder，随后我在评论中补充了新增功能、文件清单和 mock/real 双模式说明。根据 gh 查询结果，该 PR 共涉及 10 个文件，增量约 1434 行、删除 2 行，最终由仓库维护者合并。")

    heading(doc, "四、开源贡献二：helloworld Android 修复与 AI API 接入")
    paragraph(doc, "第二个代码贡献是 client2233/helloworld PR #1：fix(ui): 替换注册页缺失的 drawable 资源引用，并集成首页 AI API 调用。该 PR 创建于 2026-04-11，合并于 2026-04-12。")
    heading(doc, "4.1 问题定位", 2)
    paragraph(doc, "注册页 activity_register.xml 引用了项目中不存在的 drawable 资源，导致其他开发者构建失败；同时项目需要在首页集成 AI 问答调用能力。因此我把修复构建问题和补充 API 调用放在同一个可审查 PR 中。")
    heading(doc, "4.2 实现内容", 2)
    add_bullets(doc, [
        "替换或移除缺失 drawable：auth_register_mock_nostatus、ic_auth_back、bg_auth_input 等引用被改为项目已有资源。",
        "AndroidManifest.xml 添加 INTERNET 权限并允许 cleartext traffic，以支持本地或测试环境 API 调用。",
        "HomeFragment.kt 新增 setupAIApiCall()，通过 /v1/chat/completions 获取 AI 回复。",
        "fragment_home.xml 添加 AI 回复展示区 aiResultText。",
        "gradle 相关文件补充 OkHttp、Gson 等依赖，并处理硬编码本地 Java 路径造成的环境问题。",
    ])
    paragraph(doc, "维护者在评论中回复“没发现问题，准备合并”，随后给出 approval 并合并 PR。这说明该贡献不仅完成了功能，还通过了项目 owner 的基本审查。")

    heading(doc, "五、开源贡献三：Fixseek 项目与社区推广")
    paragraph(doc, "除参与他人仓库外，我还维护了个人开源工具 Fixseek，即 aygnep/existing-solution-finder。该仓库创建于 2026-04-29，使用 MIT License，gh 查询到截至 2026-06-09 有 6 个 star。")
    if ISSUE_IMG.exists():
        doc.add_picture(str(ISSUE_IMG), width=Cm(15.0))
        add_caption(doc, "图 2  在 ruanyf/weekly 提交 Fixseek 开源自荐 issue")
    paragraph(doc, "Fixseek 的目标是在开发者动手修 bug 或重复造轮子之前，从错误日志和问题描述中提取关键词，自动生成搜索 query，寻找已有工具、GitHub 项目、issue、workaround 或 npm 包，并给出匹配理由与安全风险提示。")
    heading(doc, "5.1 设计思路", 2)
    add_bullets(doc, [
        "从原始错误文本中提取错误 token、技术栈、协议/API 和版本等关键信息。",
        "生成多组搜索 query，而不是只搜索原始报错。",
        "支持 mock 模式和 GitHub real search 模式，兼顾演示便利性和真实搜索能力。",
        "对候选结果进行 0-100 分结构化评分，并提示 README 证据、维护状态和安全风险。",
        "默认不自动安装、clone 或执行未知代码，强调人工安全审查。",
    ])
    heading(doc, "5.2 社区互动", 2)
    paragraph(doc, "我在 ruanyf/weekly 提交 issue #9816“【开源自荐】Fixseek：在动手修 bug / 造轮子之前，先搜索已有解决方案”。issue 创建于 2026-04-30，目前状态为 OPEN。该 issue 清晰说明了安装方式、使用示例、核心功能、安全边界和后续计划，是一次面向社区读者的开源项目介绍与推广。")

    heading(doc, "六、总结与反思")
    paragraph(doc, "通过这几次贡献，我对开源软件的理解从“提交代码”扩展为“提交可维护的改变”。一次高质量贡献至少包括问题定位、代码实现、文档说明、验证证据、维护者沟通和安全边界说明。")
    paragraph(doc, "不足之处是，目前部分贡献还停留在中小规模项目或课程相关项目，缺少大型社区中更完整的 review 往返记录。后续我计划选择一个长期关注的开源项目，从文档、测试或小 bug 入手，持续参与 issue triage 和 review 回复，积累更稳定的社区身份。")

    heading(doc, "七、待补充材料清单与完善建议")
    add_bullets(doc, [
        "封面个人信息：学院、学号、姓名，以及按课程要求确定最终文件名“班级-学号-姓名-期末作业……”。",
        "如老师要求截图覆盖完整 PR 流程，建议补充 moonClll/aigc_services PR #2 的 Files changed 页面截图，展示新增 scripts/runner.py、scripts/agent_worker.py 等核心代码。",
        "建议补充 client2233/helloworld PR #1 的 merged/approved 截图，尤其是维护者“没发现问题，准备合并”的评论。",
        "如要进一步提高说服力，可补充 Fixseek npm 页面或 README 页面截图，证明项目不仅有 GitHub 仓库，也提供安装与使用说明。",
        "若课程要求区分“课程总结报告”和“开源贡献报告”两个文件，可在本报告基础上拆分为两份，课程总结控制在 5 页内，贡献报告控制在 10 页内。",
    ])

    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(footer, "PAGE")

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
