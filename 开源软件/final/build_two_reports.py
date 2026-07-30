from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path("/Users/peng/大二下/开源软件")
OUT_DIR = ROOT / "final"
COURSE_OUT = OUT_DIR / "期末作业课程总结报告-待补充个人信息.docx"
CONTRIB_OUT = OUT_DIR / "期末作业开源贡献报告-待补充个人信息.docx"
PR_IMG = ROOT / "final" / "extracted" / "pr-on-aigc.png"
ISSUE_IMG = ROOT / "贡献" / "issue.png"


def set_run_font(run, size=12, bold=False, name="宋体"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def paragraph(doc, text="", align=None, first_line=True, size=12, bold=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    fmt = p.paragraph_format
    fmt.line_spacing = 1.5
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    if first_line:
        fmt.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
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


def add_cover(doc, title):
    for _ in range(2):
        paragraph(doc, "", first_line=False)
    paragraph(doc, "开源软件与安全", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=22, bold=True)
    for _ in range(2):
        paragraph(doc, "", first_line=False)
    paragraph(doc, title, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=24, bold=True)
    for _ in range(7):
        paragraph(doc, "", first_line=False)
    for label in ["学    院      （请补充）", "学    号      （请补充）", "姓    名      （请补充）"]:
        paragraph(doc, label, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=14)
    for _ in range(3):
        paragraph(doc, "", first_line=False)
    paragraph(doc, "2026年 6月", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=14)
    doc.add_page_break()


def add_toc(doc, entries):
    paragraph(doc, "目录", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=16, bold=True)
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
    paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, size=10)


def add_table(doc, rows, widths):
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    for i, text in enumerate(rows[0]):
        table.rows[0].cells[i].text = text
    for row in rows[1:]:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text
    for row_index, row in enumerate(table.rows):
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths[i])
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, size=10.5, bold=(row_index == 0))
    return table


def finish(doc, out):
    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(footer, "PAGE")
    doc.save(out)
    print(out)


def build_course_report():
    doc = Document()
    style_doc(doc)
    add_cover(doc, "期末作业课程总结报告")
    add_toc(doc, [
        ("一、课程总体收获", "3"),
        ("二、对专业技能的收益", "3"),
        ("三、构建和维护开源软件能力的提升", "4"),
        ("四、对课程后续改进的建议", "4"),
    ])

    heading(doc, "一、课程总体收获")
    paragraph(doc, "学习《开源软件与安全》之前，我对开源软件的理解主要停留在“能在 GitHub 上找到代码、使用依赖库、参考别人的实现”。经过本课程学习后，我更清楚地认识到，开源软件不是简单的代码公开，而是由许可证、社区协作、版本演进、依赖供应链、安全治理和维护责任共同构成的软件生态。")
    paragraph(doc, "这门课对我最大的帮助，是让我从使用者视角转向贡献者和维护者视角。一个开源项目能长期运转，依靠的不只是核心功能，还包括清晰的 README、稳定的 issue/PR 流程、可复现的构建方式、依赖风险控制、变更说明和社区沟通。")

    heading(doc, "二、对专业技能的收益")
    heading(doc, "2.1 开源协作流程带来的工程表达能力", 2)
    paragraph(doc, "在 GitHub 协作、issue 管理和 pull request 流程相关内容中，我学到最直接的专业技能是如何把一次代码修改表达成维护者可理解、可审查、可合并的贡献。过去我容易只关注代码是否能运行，现在会更主动地说明问题背景、修改范围、测试方式和潜在影响。")
    paragraph(doc, "这种能力对软件工程学习很重要。真实项目中的协作不是把代码交给别人就结束，而是要让维护者知道为什么需要这个修改、它影响哪些模块、失败时如何定位、未来的人如何继续维护。")
    heading(doc, "2.2 开源安全内容带来的风险意识", 2)
    paragraph(doc, "在开源安全章节中，依赖供应链、许可证合规、敏感信息保护和最小权限原则让我意识到，安全不是项目完成后的附加项，而应该贯穿开发过程。以 AI 服务接入为例，API key 不能写入代码仓库，外部模型调用需要超时、重试和失败处理，未知代码不能自动安装或执行。")
    paragraph(doc, "这些内容给我的专业技能带来的收益，是让我在设计功能时主动考虑边界条件。例如网络请求失败后系统是否会卡住，第三方依赖是否可信，配置项是否暴露敏感信息，文档是否提醒使用者注意风险。")

    heading(doc, "三、构建和维护开源软件能力的提升")
    paragraph(doc, "课程让我认识到，构建开源软件不仅是完成核心功能，还要让项目具备被别人理解、运行、反馈和继续维护的能力。本学期我在实际贡献中逐渐形成了以下习惯。")
    add_bullets(doc, [
        "先阅读项目结构、README、API 文档和已有 issue，再决定修改范围，避免脱离项目上下文直接改代码。",
        "把较大的功能拆分为清晰模块，例如 prompt 构建、模型客户端、worker 主循环、后端回调、文档说明和测试验证。",
        "在 PR 描述中写清楚“做了什么、为什么做、改了哪些文件、如何验证”，降低维护者审查成本。",
        "为配置项、运行方式和接口契约补充文档，使贡献不仅对自己可用，也能被后续维护者复现。",
        "关注安全边界，例如环境变量、网络权限、失败回调、未知代码执行和依赖风险提示。",
    ])
    paragraph(doc, "这些提升使我对开源项目维护有了更现实的认识：维护者需要处理的不只是代码质量，还包括沟通成本、回归风险、用户文档和社区信任。")

    heading(doc, "四、对课程后续改进的建议")
    paragraph(doc, "我建议课程后续可以增加一次完整的“从 issue 到 PR 合并”的课堂实践。教师可以提供一个规模适中、问题明确的开源仓库，让同学完成 issue 分析、分支开发、提交 PR、回复 review、补充测试和复盘总结。")
    paragraph(doc, "此外，可以加入更多开源安全案例分析，例如依赖投毒、许可证冲突、密钥泄露、CI 权限配置不当等真实事件。这样可以帮助同学把安全原则和工程实践联系起来，而不是只停留在概念层面。")
    paragraph(doc, "总体来说，这门课让我更系统地理解了开源软件的协作机制和安全责任，也让我在后续参与开源贡献时更重视可维护性、可验证性和社区沟通。")

    finish(doc, COURSE_OUT)


def build_contribution_report():
    doc = Document()
    style_doc(doc)
    add_cover(doc, "期末作业开源贡献报告")
    add_toc(doc, [
        ("一、开源项目资料学习经历", "3"),
        ("二、贡献任务一：aigc_services AI agent worker", "4"),
        ("三、贡献任务二：helloworld Android 修复与 AI API 接入", "7"),
        ("四、贡献任务三：Fixseek 项目与社区推广", "7"),
        ("五、材料缺口与完善建议", "8"),
    ])

    heading(doc, "一、开源项目资料学习经历")
    paragraph(doc, "本学期我围绕 GitHub 协作流程、AI 服务工程化和开源工具发布三个方向学习开源项目资料。学习对象包括项目 README、API 对接文档、PR 讨论区、issue 页面、文件变更记录和开源工具的安装使用说明。")
    add_table(doc, [
        ["学习对象", "学习内容", "获得的收益"],
        ["GitHub PR/issue 流程", "阅读 PR 描述、review、合并记录和 issue 模板", "理解开源协作中的证据链表达，学会把代码改动写成维护者可审查的材料"],
        ["AI 服务对接资料", "学习任务领取、心跳、成功/失败回调、mock/real 模式切换", "掌握异步任务处理和模型服务接入的基本工程结构"],
        ["Fixseek 开源工具", "学习 CLI 入口、GitHub real search、README 元数据提取、安全风险提示", "理解开源工具不仅要能解决问题，还要降低误用和供应链风险"],
    ], [4.0, 5.0, 6.0])

    heading(doc, "二、贡献任务一：aigc_services AI agent worker")
    paragraph(doc, "主要贡献是向 moonClll/aigc_services 提交并合并 PR #2：Feature/add agent worker。该 PR 创建于 2026-04-26，合并于 2026-05-07，状态为 MERGED。")
    if PR_IMG.exists():
        doc.add_picture(str(PR_IMG), width=Cm(15.0))
        add_caption(doc, "图 1  PR #2 合并页面及贡献说明截图")
    heading(doc, "2.1 代码实现功能", 2)
    paragraph(doc, "该贡献为项目补充了 AI agent worker，使系统能够从后端领取学习路径生成任务，构建 prompt，调用 mock 或真实模型，并将成功或失败结果回写给后端。")
    add_bullets(doc, [
        "scripts/agent_worker.py：定义 SYSTEM_PROMPT、LEARNING_PATH_SCHEMA、NODE_TYPE_GUIDE、BASE_POLICY 和 FEEDBACK_POLICY，统一学习路径生成约束。",
        "scripts/llm_client.py：支持 mock 与 vivo real 两种模式，便于本地联调和真实模型调用分离。",
        "scripts/runner.py：实现 claim、heartbeat、LLM 调用、成功回调和失败回调，避免任务长时间卡在 running。",
        "scripts/runner_mock_flow_smoke_test.py：加入端到端 mock 冒烟测试，验证“提交问题 -> runner 处理 -> 前端轮询拿到 answer_ready=true”。",
        "README.md、api.md、AI_CONTRACT.md、.env.example：补充运行方式、接口样例、后端对接契约和环境变量说明。",
    ])
    heading(doc, "2.2 开发思路", 2)
    paragraph(doc, "这次实现的重点不是单次调用模型，而是把 AI 调用放进可靠的任务生命周期。任务被领取后要持续心跳；成功时写回 learning_path；超时、限流、非法 JSON 或上游错误时要显式失败回调。这样后端和前端都能获得明确状态，系统可维护性更好。")
    heading(doc, "2.3 PR 过程与沟通结果", 2)
    paragraph(doc, "PR 初始描述先聚焦 prompt builder，随后我在评论中补充了新增功能、文件清单和 mock/real 双模式说明。根据 gh 查询结果，该 PR 共涉及 10 个文件，增量约 1434 行、删除 2 行，最终由仓库维护者合并。")

    heading(doc, "三、贡献任务二：helloworld Android 修复与 AI API 接入")
    paragraph(doc, "第二个代码贡献是 client2233/helloworld PR #1：fix(ui): 替换注册页缺失的 drawable 资源引用，并集成首页 AI API 调用。该 PR 创建于 2026-04-11，合并于 2026-04-12。")
    heading(doc, "3.1 问题定位与实现内容", 2)
    paragraph(doc, "注册页 activity_register.xml 引用了项目中不存在的 drawable 资源，导致其他开发者构建失败；同时项目需要在首页集成 AI 问答调用能力。因此我把修复构建问题和补充 API 调用放在同一个可审查 PR 中。")
    add_bullets(doc, [
        "替换或移除缺失 drawable：auth_register_mock_nostatus、ic_auth_back、bg_auth_input 等引用被改为项目已有资源。",
        "AndroidManifest.xml 添加 INTERNET 权限并允许 cleartext traffic，以支持本地或测试环境 API 调用。",
        "HomeFragment.kt 新增 setupAIApiCall()，通过 /v1/chat/completions 获取 AI 回复。",
        "fragment_home.xml 添加 AI 回复展示区 aiResultText。",
        "gradle 相关文件补充 OkHttp、Gson 等依赖，并处理硬编码本地 Java 路径造成的环境问题。",
    ])
    heading(doc, "3.2 沟通过程与贡献结果", 2)
    paragraph(doc, "维护者在评论中回复“没发现问题，准备合并”，随后给出 approval 并合并 PR。这说明该贡献不仅完成了功能，还通过了项目 owner 的基本审查。")

    heading(doc, "四、贡献任务三：Fixseek 项目与社区推广")
    paragraph(doc, "除参与他人仓库外，我还维护了个人开源工具 Fixseek，即 aygnep/existing-solution-finder。该仓库创建于 2026-04-29，使用 MIT License，gh 查询到截至 2026-06-09 有 6 个 star。")
    if ISSUE_IMG.exists():
        doc.add_picture(str(ISSUE_IMG), width=Cm(15.0))
        add_caption(doc, "图 2  在 ruanyf/weekly 提交 Fixseek 开源自荐 issue")
    paragraph(doc, "Fixseek 的目标是在开发者动手修 bug 或重复造轮子之前，从错误日志和问题描述中提取关键词，自动生成搜索 query，寻找已有工具、GitHub 项目、issue、workaround 或 npm 包，并给出匹配理由与安全风险提示。")
    heading(doc, "4.1 设计思路", 2)
    add_bullets(doc, [
        "从原始错误文本中提取错误 token、技术栈、协议/API 和版本等关键信息。",
        "生成多组搜索 query，而不是只搜索原始报错。",
        "支持 mock 模式和 GitHub real search 模式，兼顾演示便利性和真实搜索能力。",
        "对候选结果进行 0-100 分结构化评分，并提示 README 证据、维护状态和安全风险。",
        "默认不自动安装、clone 或执行未知代码，强调人工安全审查。",
    ])
    heading(doc, "4.2 社区互动与结果", 2)
    paragraph(doc, "我在 ruanyf/weekly 提交 issue #9816“【开源自荐】Fixseek：在动手修 bug / 造轮子之前，先搜索已有解决方案”。issue 创建于 2026-04-30，目前状态为 OPEN。该 issue 清晰说明了安装方式、使用示例、核心功能、安全边界和后续计划，是一次面向社区读者的开源项目介绍与推广。")

    heading(doc, "五、材料缺口与完善建议")
    paragraph(doc, "通过以上贡献，我对开源贡献的理解从“提交代码”扩展为“提交可维护的改变”。一次高质量贡献至少包括问题定位、代码实现、文档说明、验证证据、维护者沟通和安全边界说明。")
    add_bullets(doc, [
        "封面个人信息：学院、学号、姓名，以及按课程要求确定最终文件名“班级-学号-姓名-期末作业开源贡献报告”。",
        "建议补充 moonClll/aigc_services PR #2 的 Files changed 页面截图，展示新增 scripts/runner.py、scripts/agent_worker.py 等核心代码。",
        "建议补充 client2233/helloworld PR #1 的 merged/approved 截图，尤其是维护者“没发现问题，准备合并”的评论。",
        "如要进一步提高说服力，可补充 Fixseek npm 页面或 README 页面截图，证明项目不仅有 GitHub 仓库，也提供安装与使用说明。",
    ])

    finish(doc, CONTRIB_OUT)


def main():
    build_course_report()
    build_contribution_report()


if __name__ == "__main__":
    main()
