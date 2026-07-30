import os
import shutil
import sys
from textwrap import dedent


PROJECT = "/Users/peng/Claude-sources/ExamPass-Assistant"
OUT_DIR = "/Users/peng/大二下/数据库/期末复习输出/exampass_v2_optimized"
NOTE_PICS = "/Users/peng/college-sources/2-DBMS-note/pics"

sys.path.insert(0, os.path.join(PROJECT, "scripts"))
from template_engine import save_combined_html, save_knowledge_html, save_test


def slide(page, file_name, label, text):
    return {
        "page": page,
        "label": label,
        "img": f"assets/{file_name}",
        "text": text,
    }


SLIDES = {
    "roadmap": [
        slide("road-1", "DBMS.png", "源笔记图解 · DBMS 总览", "数据库系统位于应用程序与数据之间，负责数据模型、查询处理、存储管理、事务管理。"),
        slide("road-2", "DataIndependence01.png", "源笔记图解 · 三级模式与数据独立性", "外模式、概念模式、内模式构成数据库三层抽象，降低应用与物理存储之间的耦合。"),
        slide("road-3", "DesignPath.png", "源笔记图解 · 从坏设计到好设计", "模式设计的目标是减少冗余和异常，同时保持信息不丢失。"),
    ],
    "er": [
        slide("er-1", "manytomany.png", "源笔记图片 · 多对多联系", "多对多联系需要单独转换为联系关系，包含两端实体主键和联系属性。"),
        slide("er-2", "manytoone.png", "源笔记图片 · 多对一联系", "多对一联系通常在多的一端加入一的一端主键作为外键。"),
        slide("er-3", "onetoone.png", "源笔记图片 · 一对一联系", "一对一可把外键放在任一侧，常选参与更完全或查询更频繁的一侧，并加唯一约束。"),
        slide("er-4", "weakEntity.png", "源笔记图片 · 弱实体", "弱实体自身不足以唯一标识，需要依赖强实体主键和自己的部分键。"),
        slide("er-5", "ER_IsaExample.png", "源笔记图片 · ISA 继承", "父类保存公共属性，子类主键同时作为外键引用父类。"),
        slide("er-6", "ERtoRelation.png", "源笔记图片 · ER 转关系模式", "从 ER 图到关系表时，基数约束决定外键位置，联系属性要保留。"),
    ],
    "sql": [
        slide("sql-1", "img_inner_join.png", "源笔记图片 · INNER JOIN", "内连接只保留左右两表匹配成功的行。"),
        slide("sql-2", "img_left_join.png", "源笔记图片 · LEFT JOIN", "左连接保留左表所有行，右表无匹配时补 NULL。"),
        slide("sql-3", "聚合分组.png", "源笔记图片 · 分组聚合", "GROUP BY 先分组，再在每组上计算 COUNT、SUM、AVG 等聚集值。"),
        slide("sql-4", "代数-选择.png", "源笔记图片 · 选择", "关系代数选择 σ 对元组做行过滤。"),
        slide("sql-5", "代数-投影.png", "源笔记图片 · 投影", "投影 π 保留指定属性，在集合语义下会去重。"),
        slide("sql-6", "代数-条件连接.png", "源笔记图片 · 条件连接", "条件连接可理解为先笛卡尔积，再按连接条件筛选。"),
        slide("sql-7", "除法.png", "源笔记图片 · 除法", "除法常用于“满足所有条件”的查询。"),
        slide("sql-8", "TAU.png", "源笔记图片 · 排序", "τ 表示排序，SQL 中对应 ORDER BY。"),
    ],
    "normal": [
        slide("nf-1", "keys1.png", "源笔记图片 · 候选键启发", "不在任何 FD 右部的属性必须进入候选键。"),
        slide("nf-2", "极小函数依赖集.png", "源笔记图片 · 极小函数依赖集", "3NF 综合算法通常先求极小覆盖，再按依赖建表。"),
        slide("nf-3", "三范式分解算法.png", "源笔记图片 · 3NF 分解算法", "3NF 分解兼顾无损连接和保持函数依赖。"),
        slide("nf-4", "判断无损分解.png", "源笔记图片 · 判断无损分解", "表格 chase 算法通过行列标记判断分解是否无损。"),
        slide("nf-5", "多值依赖.png", "源笔记图片 · 多值依赖", "多值依赖描述同一 X 下两组属性可独立组合。"),
        slide("nf-6", "修复BNCF.png", "源笔记图片 · 修复 BCNF", "发现 BCNF 违例后按 X+ 拆分并递归检查。"),
    ],
    "query": [
        slide("qp-1", "表达式数.png", "源笔记图片 · 表达式树", "SQL 先变成关系代数表达式树，再做等价变换。"),
        slide("qp-2", "代数-选择.png", "源笔记图片 · 选择下推", "选择条件越早执行，中间结果越小。"),
        slide("qp-3", "代数-投影.png", "源笔记图片 · 投影下推", "投影下推能减少列宽，但不能丢连接属性和输出属性。"),
        slide("qp-4", "广义投影.png", "源笔记图片 · 广义投影", "广义投影可在投影时计算表达式。"),
        slide("qp-5", "BlockStore.png", "源笔记图片 · 块存储", "物理计划需要考虑块、索引、扫描和连接代价。"),
    ],
    "recovery": [
        slide("rec-1", "崩溃回复的方法.png", "源笔记图片 · 崩溃恢复总览", "恢复系统通过日志在崩溃后撤销未提交事务、重做已提交事务。"),
        slide("rec-2", "Undo方法.png", "源笔记图片 · Undo logging", "Undo 保存旧值，未完成事务从后往前恢复旧值。"),
        slide("rec-3", "Redo方法.png", "源笔记图片 · Redo logging", "Redo 保存新值，已提交事务从前往后重做新值。"),
        slide("rec-4", "checkpoint方法.png", "源笔记图片 · Checkpoint", "检查点减少恢复时需要扫描的日志范围。"),
        slide("rec-5", "串行调度.png", "源笔记图片 · 串行调度", "可串行化调度的目标是等价于某个串行执行顺序。"),
        slide("rec-6", "升级锁导致的死锁例子.png", "源笔记图片 · 锁升级死锁", "多个事务同时持有读锁并升级写锁时可能互相等待。"),
        slide("rec-7", "意向锁的兼容矩阵.png", "源笔记图片 · 意向锁兼容矩阵", "多粒度锁通过 IS/IX 在祖先节点声明对子节点的读写意图。"),
        slide("rec-8", "anGrantDiagramExample.png", "源笔记图片 · 授权图", "授权图用于判断 WITH GRANT OPTION 与 REVOKE CASCADE 的权限传播。"),
    ],
}


KCS = {
    key: [{"label": s["label"], "importance": "key", "source_refs": [s["page"]]} for s in slides]
    for key, slides in SLIDES.items()
}


def tldr(text):
    return f'<div class="tldr"><strong>一句话结论：</strong>{text}</div>'


def check(question, answer):
    return (
        '<div class="checkpoint"><strong>自测：</strong>' + question +
        '<details class="cp-answer"><summary>参考答案</summary>' + answer +
        '</details></div>'
    )


def q(question, answer, explanation, points=6, qtype="short", options=None, pitfall=""):
    item = {
        "type": qtype,
        "points": points,
        "question": question,
        "answer": answer,
        "explanation": explanation,
        "pitfall": pitfall,
    }
    if options is not None:
        item["options"] = options
    return item


def copy_assets():
    os.makedirs(os.path.join(OUT_DIR, "assets"), exist_ok=True)
    names = {s["img"].replace("assets/", "") for slides in SLIDES.values() for s in slides}
    for name in sorted(names):
        src = os.path.join(NOTE_PICS, name)
        dst = os.path.join(OUT_DIR, "assets", name)
        if os.path.exists(src):
            shutil.copy2(src, dst)


def patch_generated_html(path):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
    html = html.replace("<h1></h1>\n", "").replace("<h1></h1>", "")
    html = html.replace("📑 原始幻灯片对照", "📑 源笔记图片对照")
    old = """    } else {
      card.classList.add('correct');
      badge.className = 'badge badge-ref';
      badge.textContent = LABELS.reference_label;
    }"""
    new = """    } else {
      card.classList.add('correct');
      badge.className = 'badge badge-ref';
      badge.textContent = '自查';
      correctEl.innerHTML = '<div class=\"answer-block\"><strong>参考答案/评分点：</strong>' + (q.answer || '') + '</div><div class=\"answer-block\"><strong>自评说明：</strong>主观题按参考答案自评，系统暂记本题满分用于完成度统计。</div>';
      score += q.points;
    }"""
    html = html.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def combined(name, title, body, questions, slides_key, subtitle, minutes):
    path = os.path.join(OUT_DIR, name)
    save_combined_html(
        dedent(body),
        questions,
        path,
        title,
        slides=SLIDES.get(slides_key),
        kcs=KCS.get(slides_key),
        subtitle=subtitle,
        duration_minutes=minutes,
    )
    patch_generated_html(path)


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    copy_assets()

    combined(
        "00-v2整体认知链路.html",
        "数据库系统 v2.0 复习总链路",
        f"""
        <h2>Hook：这门课其实只问一件事 <span data-slides="road-1"></span></h2>
        <p>数据库系统不是零散概念堆，而是在回答：<span class="kp">现实数据怎样被建模、怎样被查询、怎样被优化、怎样在并发和崩溃下仍然正确。</span></p>
        {tldr('把复习路线压成一条链：ER 建模 -> SQL/代数查询 -> 范式修表 -> 查询处理优化 -> 恢复 -> 并发与授权。')}
        <h3>Why：为什么先看总链路</h3>
        <p><span class="exp">近年卷面结构稳定：Data Models、SQL/RA、Normal Form、Query Processing、Concurrency、Recovery、Authorization。按链路复习能避免「每章都看了，但大题没有套路」。</span></p>
        <h3>What：七个主学习节点</h3>
        <table>
          <tr><th>节点</th><th>考试任务</th><th>必会产出</th></tr>
          <tr><td>ER 与关系模型</td><td>把图转表</td><td>表名、属性、PK、FK、参照动作、CREATE TABLE</td></tr>
          <tr><td>SQL 与关系代数</td><td>写查询/手算查询</td><td>连接中间表、NULL、集合运算、除法、SQL 转 RA</td></tr>
          <tr><td>范式与分解</td><td>修坏表</td><td>闭包、所有候选键、3NF/BCNF、无损与保持依赖</td></tr>
          <tr><td>查询处理与优化</td><td>解释 DBMS 怎么执行</td><td>表达式树、逻辑优化、物理计划、连接估计</td></tr>
          <tr><td>崩溃恢复</td><td>崩溃后修数据库</td><td>WAL、Undo/Redo 集、checkpoint、恢复后值</td></tr>
          <tr><td>并发控制</td><td>多人同时操作也正确</td><td>优先图、拓扑序、2PL、锁序列、死锁</td></tr>
          <tr><td>授权</td><td>权限传播和撤销</td><td>GRANT、WITH GRANT OPTION、REVOKE CASCADE/RESTRICT、授权图</td></tr>
        </table>
        <h3>How：做题顺序</h3>
        <ol>
          <li>先打开本页，建立总链路。</li>
          <li>每章先读“知识清单”，再切到“章节测试”。</li>
          <li>把章节测试里的综合题当作模板题抄步骤。</li>
          <li>全部章节过完后做模拟期末，再用答案速查逐题复盘。</li>
        </ol>
        {check('为什么范式、恢复、并发要放在重点复习区？', '因为近年真题里它们稳定以大题出现，评分点明确，且靠模板化步骤最容易提分。')}
        """,
        [
            q("请按顺序写出本资料的主复习链路。", "ER -> SQL/RA -> 范式 -> 查询处理优化 -> 恢复 -> 并发 -> 授权 -> 模拟期末。", "这是后续所有章节的导航。", 10, pitfall="不要漏掉查询处理优化，它现在已经是 v2.0 独立章节。"),
            q("为什么最后才做模拟期末？", "模拟卷是跨章综合训练，先过章节模板能减少盲做。", "模拟卷应当用于查漏补缺。", 10),
        ],
        "roadmap",
        "v2.0 合并页：总链路 + 自测",
        15,
    )

    combined(
        "01-v2ER与关系模型.html",
        "ER 与关系模型 v2.0 合并页",
        f"""
        <h2>Hook：ER 图题交的不是图，是可建表的关系模式 <span data-slides="er-6"></span></h2>
        <p><span class="exp">真题 Data Models 常要求把 ER 图转换成 3NF 关系模式，并列出主键、外键、参照表，有时还要写 SQL DDL。扣分点通常是漏联系属性、漏外键参照、把可空动作写错。</span></p>
        {tldr('实体变表；1:N 在 N 端放外键；M:N 单独建联系表；弱实体带 owner 主键；ISA 子类主键同时是外键。')}
        <h3>Why：为什么 M:N 必须单独成表 <span data-slides="er-1"></span></h3>
        <p><span class="kp">多对多联系不能只把一侧主键塞进另一侧。</span><span class="exp">学生选课需要 Enroll(sid,cid,grade)，其中 grade 是联系属性，只能放在联系表。</span></p>
        <h3>What：基数约束转表规则 <span data-slides="er-2"></span><span data-slides="er-3"></span></h3>
        <table>
          <tr><th>ER 结构</th><th>关系模式转换</th><th>考试陷阱</th></tr>
          <tr><td>1:N</td><td>N 端加入 1 端主键作 FK；联系属性也可放 N 端</td><td>别反放，否则一行放不下多个 N</td></tr>
          <tr><td>1:1</td><td>任选一端放 FK，通常选全参与一端，并加 UNIQUE</td><td>若全参与可设 NOT NULL</td></tr>
          <tr><td>M:N</td><td>新建联系表，含两端 PK 作 FK，常用联合 PK</td><td>联系属性放联系表</td></tr>
          <tr><td>弱实体</td><td>弱实体表含 owner PK + partial key，二者组成 PK</td><td>owner FK 通常不能 SET NULL</td></tr>
          <tr><td>ISA</td><td>父类表 + 子类表，子类 PK 同时 FK 指向父类</td><td>子类 FK 属于 PK，不可随意置空</td></tr>
        </table>
        <h3>How：真题输出模板</h3>
        <table>
          <tr><th>关系</th><th>属性</th><th>PK</th><th>FK / 参照表</th><th>参照动作</th></tr>
          <tr><td>Student</td><td>sid, name, dept</td><td>sid</td><td>-</td><td>-</td></tr>
          <tr><td>Course</td><td>cid, title</td><td>cid</td><td>-</td><td>-</td></tr>
          <tr><td>Enroll</td><td>sid, cid, grade</td><td>sid,cid</td><td>sid -> Student, cid -> Course</td><td>删除父记录通常 RESTRICT；若题目说明级联才 CASCADE</td></tr>
          <tr><td>Teacher</td><td>tid, name</td><td>tid</td><td>-</td><td>-</td></tr>
          <tr><td>Teach</td><td>tid, cid, term</td><td>tid,cid,term</td><td>tid -> Teacher, cid -> Course</td><td>term 是联系属性，参与主键以支持多学期</td></tr>
        </table>
        <pre><code>CREATE TABLE Enroll (
  sid INT,
  cid INT,
  grade INT,
  PRIMARY KEY (sid, cid),
  FOREIGN KEY (sid) REFERENCES Student(sid) ON DELETE RESTRICT,
  FOREIGN KEY (cid) REFERENCES Course(cid) ON DELETE RESTRICT
);</code></pre>
        <blockquote>易错：只有 FK 可空且不属于主键/NOT NULL 时，才适合 ON DELETE SET NULL；若 FK 是联合主键的一部分，SET NULL 会破坏主键。</blockquote>
        {check('弱实体表为什么不能只用 partial key 做主键？', 'partial key 只在同一个 owner 内唯一，必须加 owner 的主键才能全局唯一。')}
        """,
        [
            q("把 Student-Course 的 M:N 选课联系转换为关系模式，选课有 grade。", "Enroll(sid FK->Student, cid FK->Course, grade, PK(sid,cid))。", "M:N 必须单独成表，联系属性 grade 放联系表。", 10, "essay", pitfall="不要把 grade 放进 Student 或 Course。"),
            q("弱实体 Dependent 依赖 Employee(emp_id)，部分键为 name，应如何建表？", "Dependent(emp_id FK->Employee, name, ..., PK(emp_id,name))。", "弱实体主键包含 owner 主键。", 8),
            q("1:N 联系 Department-Employee 中 Department 管理多个 Employee，外键放哪里？", "放 Employee 端，例如 Employee(..., dept_id FK->Department)。", "N 端放 FK。", 6),
            q("写出 Enroll 表的 CREATE TABLE 关键约束。", "PRIMARY KEY(sid,cid)，FOREIGN KEY(sid) REFERENCES Student(sid)，FOREIGN KEY(cid) REFERENCES Course(cid)。若 sid/cid 是主键部分，不适合 SET NULL。", "DDL 题重点是 PK/FK/参照动作。", 12, "code"),
            q("ISA 中 GraduateStudent 是 Student 子类，常见关系模式是什么？", "Student(sid PK,...); GraduateStudent(sid PK/FK->Student, advisor, ...)。", "子类 sid 既是主键也是外键。", 8),
            q("删除父表 Course 时，什么时候可以 SET NULL？", "只有子表外键允许 NULL 且不是主键/NOT NULL 时可以；若在 Enroll(sid,cid) 主键中，应 RESTRICT 或按题意 CASCADE。", "参照动作要看约束。", 8),
        ],
        "er",
        "满分 52 分",
        35,
    )

    combined(
        "02-v2SQL与关系代数.html",
        "SQL 与关系代数 v2.0 合并页",
        f"""
        <h2>Hook：SQL 手算题不是靠感觉，是靠逻辑执行顺序 <span data-slides="sql-3"></span></h2>
        <p><span class="exp">真题会给小表让你算输出，也会要求 SQL 与关系代数互译。稳妥做法是先列 FROM/JOIN 的中间表，再按 WHERE、GROUP BY、HAVING、SELECT、DISTINCT、ORDER BY 推。</span></p>
        {tldr('SQL 逻辑顺序：FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> DISTINCT -> ORDER BY；RA 优化：选择下推、投影下推、连接替代笛卡尔积。')}
        <h3>Why：WHERE 和 HAVING 不能混</h3>
        <p><span class="kp">WHERE 过滤原始行，HAVING 过滤分组后的组。</span><span class="exp">COUNT(*) > 3 这类聚集条件必须等分组后才存在。</span></p>
        <h3>What：JOIN 与 NULL <span data-slides="sql-1"></span><span data-slides="sql-2"></span></h3>
        <table>
          <tr><th>结构</th><th>语义</th><th>易错</th></tr>
          <tr><td>INNER JOIN</td><td>只保留匹配行</td><td>不匹配行消失</td></tr>
          <tr><td>LEFT JOIN</td><td>保留左表全部行，右表缺失补 NULL</td><td>COUNT(*) 会数 NULL 扩展行，COUNT(col) 不数 NULL</td></tr>
          <tr><td>NATURAL JOIN</td><td>所有同名列自动等值，且只留一份</td><td>同名非键列也会参与连接，可能误连</td></tr>
        </table>
        <h3>What：集合、子查询与全称量词 <span data-slides="sql-7"></span></h3>
        <ul>
          <li><span class="kp">UNION/INTERSECT/EXCEPT：</span>两边列数和兼容类型一致；SQL 集合运算通常默认去重。</li>
          <li><span class="kp">EXISTS：</span>判断子查询是否返回行，适合相关子查询。</li>
          <li><span class="kp">“满足所有”：</span>关系代数用除法；SQL 常用 NOT EXISTS 双重否定。</li>
          <li><span class="kp">NOT IN + NULL：</span>子查询若含 NULL，结果可能变 UNKNOWN，考试要特别小心。</li>
        </ul>
        <h3>How：SQL 转 RA 并优化 <span data-slides="sql-4"></span><span data-slides="sql-5"></span><span data-slides="sql-6"></span></h3>
        <pre><code>SELECT R.A, S.D
FROM R, S
WHERE R.C=S.C AND R.B='x' AND S.E=2</code></pre>
        <p>未优化：π_{{R.A,S.D}}(σ_{{R.C=S.C AND R.B='x' AND S.E=2}}(R × S))</p>
        <p>优化后：<span class="kp">π_{{R.A,S.D}}(σ_{{R.B='x'}}(R) ⋈_{{R.C=S.C}} σ_{{S.E=2}}(S))</span></p>
        <blockquote>投影下推不能丢连接属性。例如提前投影 R(A) 会丢掉 R.C，后面无法与 S.C 连接。</blockquote>
        {check('关系代数投影和 SQL SELECT 默认是否都会去重？', '关系代数投影按集合语义去重；SQL SELECT 默认不去重，必须写 DISTINCT 才去重。')}
        """,
        [
            q("SQL 逻辑处理顺序是什么？", "FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> DISTINCT -> ORDER BY。", "这是手算输出的顺序，不是书写顺序。", 8, pitfall="不要把 HAVING 放到 GROUP BY 前理解。"),
            q("COUNT(*) 与 COUNT(col) 在 NULL 上有什么区别？", "COUNT(*) 数行；COUNT(col) 只数 col 非 NULL 的行。", "外连接题常考。", 8),
            q("NATURAL JOIN 的危险点是什么？", "所有同名列都会自动等值连接，且结果只保留一份同名列；同名非键列会改变结果。", "考试要先列出同名属性。", 8),
            q("R(A,B)={(1,2),(1,3),(2,2)}，S(B,C)={(2,5),(2,7),(3,9)}。SELECT R.A,COUNT(*),SUM(S.C) FROM R JOIN S ON R.B=S.B GROUP BY R.A HAVING COUNT(*)>1 输出？", "连接后 A=1 有 C=5,7,9 三行，COUNT=3，SUM=21；A=2 有 C=5,7 两行，COUNT=2，SUM=12。输出 (1,3,21),(2,2,12)。", "先连接，再分组，再 HAVING。", 12, "calc"),
            q("“选出选修了所有必修课的学生”用 SQL 写法模板是什么？", "SELECT s.sid FROM Student s WHERE NOT EXISTS (SELECT * FROM RequiredCourse c WHERE NOT EXISTS (SELECT * FROM Enroll e WHERE e.sid=s.sid AND e.cid=c.cid));", "双重 NOT EXISTS 表达全称量词。", 12, "code", pitfall="不要用 COUNT 简化，除非题目保证无重复且必修课集合明确。"),
            q("将 SELECT R.A,S.D FROM R,S WHERE R.C=S.C AND R.B='x' AND S.E=2 转为优化 RA。", "π_{R.A,S.D}(σ_{R.B='x'}(R) ⋈_{R.C=S.C} σ_{S.E=2}(S))。", "选择下推、连接替代笛卡尔积、最后投影。", 10),
            q("UNION 默认是否去重？两边需要满足什么条件？", "默认去重；两边列数相同且对应列类型兼容。", "UNION ALL 才保留重复。", 6),
            q("投影下推最容易丢掉什么属性？", "连接属性、选择属性和最终输出属性。", "下推前先标出后续还要用的列。", 6),
        ],
        "sql",
        "满分 70 分",
        45,
    )

    combined(
        "03-v2范式与分解.html",
        "范式与分解 v2.0 合并页",
        f"""
        <h2>Hook：范式题的本质是“用依赖修坏表” <span data-slides="nf-6"></span></h2>
        <p><span class="exp">真题不是只问定义，而是连续问闭包、所有候选键、FD 是否蕴含、3NF/BCNF 违例、分解是否无损和保持依赖。每一步都能按模板拿分。</span></p>
        {tldr('闭包求键，键判范式，违例做分解；3NF 保依赖，BCNF 更干净但可能丢依赖。')}
        <h3>How：候选键三步模板 <span data-slides="nf-1"></span></h3>
        <ol>
          <li>必含属性：不出现在任何 FD 右部的属性，必须在每个候选键中。</li>
          <li>闭包扩展：从必含属性开始，逐个加入候选属性，算 X+ 是否覆盖 R。</li>
          <li>最小性检验：删掉任一属性后不再是超键，才是候选键。</li>
        </ol>
        <h3>Worked example：列所有候选键并判 BCNF</h3>
        <p>R(A,B,C,D,E), F={{A->C, B->D, CD->E, E->A}}。B 不在任何右部，所以每个 key 必含 B。B+={{B,D}}，还缺 A/C/E 环；试加 A 得 AB+={{A,B,C,D,E}}，加 C 得 BC+={{A,B,C,D,E}}，加 E 得 BE+={{A,B,C,D,E}}。因此候选键是 <span class="kp">AB、BC、BE</span>。</p>
        <p>A->C 中 A+={{A,C}}，A 不是超键，右部 C 虽是主属性但 BCNF 不接受主属性例外，所以 <span class="kp">违反 BCNF</span>；在 3NF 中因为 C 是主属性，此依赖不违例。</p>
        <h3>How：BCNF 分解迭代模板</h3>
        <p>若 X->Y 违反 BCNF，先求 X+，把 R 拆成 <span class="kp">R1=X+</span> 和 <span class="kp">R2=R-X+ + X</span>，再对每个子关系投影 FD 并递归检查。BCNF 分解通常无损，但不一定保持依赖。</p>
        <h3>How：3NF 综合算法 <span data-slides="nf-2"></span><span data-slides="nf-3"></span></h3>
        <ol>
          <li>求极小覆盖。</li>
          <li>对每条 X->A 建关系 XA，可合并相同左部。</li>
          <li>若没有任何关系包含候选键，补一个候选键关系。</li>
          <li>删除被其他关系包含的冗余关系。</li>
        </ol>
        <h3>How：无损与保持依赖 <span data-slides="nf-4"></span></h3>
        <p><span class="kp">二元分解快捷判据：</span>R 分解为 R1、R2，若 (R1∩R2)->R1 或 (R1∩R2)->R2，则无损。多表用 chase：出现一行全 a 则无损。</p>
        <p><span class="kp">保持依赖：</span>把 F 投影到各子关系，合并后看能否推出原 F。不能只看“每个子表都好看”。</p>
        <h3>What：MVD 与 4NF <span data-slides="nf-5"></span></h3>
        <p>A ->-> B 表示同一 A 下 B 与剩余属性可独立组合。FD 都是 MVD，但 MVD 不能像 FD 那样随便拆右部。4NF 要求每个非平凡 MVD 的左部是超键。</p>
        {check('R(A,B,C,D,E), F={A->C,B->D,CD->E,E->A} 的候选键有哪些？', 'AB、BC、BE。B 必含；B 分别加 A/C/E 都能推出全部属性，且最小。')}
        """,
        [
            q("R(A,B,C,D,E), F={A->C,B->D,CD->E,E->A}，列所有候选键并说明 A->C 是否违反 BCNF/3NF。", "候选键为 AB、BC、BE。B 不在任何右部，必含；B+={B,D}，加 A/C/E 均可推出全部。A+={A,C}，A 不是超键，A->C 违反 BCNF；C 是主属性，所以不违反 3NF。", "完整推导比只写结论更重要。", 18, "essay", pitfall="不要只写一个候选键；题目常要求 all keys。"),
            q("BCNF 分解遇到违例 X->Y 时怎么拆？", "求 X+，拆成 R1=X+ 与 R2=R-X+ + X，对子关系投影 FD 并递归检查。", "BCNF 分解无损但可能不保持依赖。", 8),
            q("二元分解 R->R1,R2 的无损快捷判据是什么？", "若 (R1∩R2)->R1 或 (R1∩R2)->R2，则无损。", "交集必须能函数决定某一边。", 8),
            q("给 R(A,B,C), F={A->B}，分解 R1(A,B), R2(A,C) 是否无损？是否保持依赖？", "交集 A，A->AB，所以无损；A->B 完全在 R1 中，保持依赖。", "同时判断两个性质。", 10),
            q("3NF 综合算法为什么要补一个候选键关系？", "保证无损连接；若已有某个关系包含候选键则不用补。", "补键是常见漏步。", 8),
            q("A->->B 的含义是什么？", "同一 A 下，B 的取值集合与其余属性可独立组合；满足元组交换性质。", "MVD 不等同于 FD。", 6),
            q("判断：MVD 的右部可以像 FD 一样任意拆分。", "错误。", "源笔记强调 MVD 不可按 FD 的规则随意拆分右部。", 4, "tf", pitfall="FD 都是 MVD，但 MVD 的推理规则不同。"),
        ],
        "normal",
        "满分 62 分",
        50,
    )

    combined(
        "04-v2查询处理与优化.html",
        "查询处理与优化 v2.0 合并页",
        f"""
        <h2>Hook：优化题问的是“同一个查询，怎样少做无用功” <span data-slides="qp-1"></span></h2>
        <p><span class="exp">查询处理把 SQL 解析为逻辑计划，再变换为更小的逻辑计划，最后选择扫描、索引、连接算法等物理计划。真题常让你写未优化 RA、优化 RA，并解释为什么能优化。</span></p>
        {tldr('先把 SQL 变表达式树，再做选择/投影下推和连接重排，最后按统计信息选择物理算子。')}
        <h3>What：查询处理流水线</h3>
        <table>
          <tr><th>阶段</th><th>产物</th><th>考试问法</th></tr>
          <tr><td>解析与检查</td><td>语法树、属性/表名检查</td><td>SQL 是否合法</td></tr>
          <tr><td>逻辑计划</td><td>关系代数表达式树</td><td>SQL 转 RA</td></tr>
          <tr><td>逻辑优化</td><td>等价但更小的表达式</td><td>选择下推、投影下推、连接替代 ×</td></tr>
          <tr><td>物理优化</td><td>scan/index/join 算法</td><td>何时用索引、连接顺序、连接大小估计</td></tr>
        </table>
        <h3>How：逐步优化模板 <span data-slides="qp-2"></span><span data-slides="qp-3"></span></h3>
        <p>SQL：SELECT R.A,S.D FROM R,S WHERE R.C=S.C AND R.B='x' AND S.E=2</p>
        <ol>
          <li>未优化：π_{{R.A,S.D}}(σ_{{R.C=S.C AND R.B='x' AND S.E=2}}(R × S))</li>
          <li>拆选择：π_{{R.A,S.D}}(σ_{{R.C=S.C}}(σ_{{R.B='x'}}(R) × σ_{{S.E=2}}(S)))</li>
          <li>用连接替代 ×+σ：π_{{R.A,S.D}}(σ_{{R.B='x'}}(R) ⋈_{{R.C=S.C}} σ_{{S.E=2}}(S))</li>
          <li>投影下推：保留 R.A,R.C 和 S.C,S.D；不能丢连接列。</li>
        </ol>
        <h3>What：物理计划和代价 <span data-slides="qp-5"></span></h3>
        <p><span class="kp">选择率越低的条件越早做越好。</span><span class="exp">若 R 有 1000 行，B='x' 只剩 50 行，先筛 R 再连接通常比先 R×S 便宜得多。</span></p>
        <p>连接大小估计常用模板：若 R.A 是 S.A 的外键且每个 R 元组都匹配一个 S 元组，则 |R ⋈ S| 约等于 |R|；若没有约束，需用值域/选择率估计。</p>
        <h3>How：物理算子选择</h3>
        <ul>
          <li>小表：全表扫描可接受。</li>
          <li>高选择率谓词且有索引：优先考虑索引扫描。</li>
          <li>等值连接：可考虑 hash join / sort-merge join；有索引时可考虑 index nested-loop。</li>
          <li>输出需要 ORDER BY：若已有合适索引或 sort-merge 结果，可减少排序成本。</li>
        </ul>
        {check('投影下推时必须保留哪三类属性？', '最终输出属性、后续选择条件属性、后续连接条件属性。')}
        """,
        [
            q("查询处理四阶段是什么？", "解析与检查、逻辑计划、逻辑优化、物理优化。", "每阶段对应不同产物。", 8),
            q("把 SELECT R.A,S.D FROM R,S WHERE R.C=S.C AND R.B='x' AND S.E=2 写成未优化 RA。", "π_{R.A,S.D}(σ_{R.C=S.C AND R.B='x' AND S.E=2}(R × S))。", "先笛卡尔积再选择是未优化形式。", 10),
            q("上述查询的优化 RA 是什么？", "π_{R.A,S.D}(σ_{R.B='x'}(R) ⋈_{R.C=S.C} σ_{S.E=2}(S))。投影下推时还要保留 R.C/S.C。", "选择下推与连接替代笛卡尔积。", 12),
            q("R 有 1000 行，S 有 2000 行，R.b='x' 选择后剩 50 行。为什么先选择 R 再连接？", "中间结果从最多 1000×2000 的组合，变成 50 与 S 连接，显著减少 I/O 和比较次数。", "选择率低的谓词适合下推。", 8, "calc"),
            q("投影下推能否把 R.C 丢掉？", "不能。R.C 是后续连接条件 R.C=S.C 的属性。", "投影下推不能丢连接列。", 6),
            q("外键连接 R.fk=S.pk 且每个 R 元组都有匹配时，|R ⋈ S| 估计约为多少？", "约为 |R|。", "外键到主键通常每个 R 行匹配一个 S 行。", 6),
            q("什么时候优先考虑索引扫描？", "谓词选择率低、目标属性上有合适索引，并且随机 I/O 成本可接受时。", "高选择率时全表扫描可能更好。", 6),
        ],
        "query",
        "满分 56 分",
        45,
    )

    combined(
        "05-v2恢复并发授权.html",
        "恢复、并发与授权 v2.0 合并页",
        f"""
        <h2>Hook：事务题都在问“失败和并发时还正确吗” <span data-slides="rec-1"></span></h2>
        <p><span class="exp">恢复题问崩溃后数据库怎么回到正确状态；并发题问交错执行是否等价于串行；授权题问权限传播和撤销后谁还保留权限。</span></p>
        {tldr('恢复看 WAL、Undo/Redo 和 checkpoint；并发看优先图、2PL 和锁；授权看 WITH GRANT OPTION、CASCADE/RESTRICT 和 owner 路径。')}
        <h3>What：三类日志规则 <span data-slides="rec-2"></span><span data-slides="rec-3"></span></h3>
        <table>
          <tr><th>日志</th><th>记录值</th><th>写盘/提交规则</th><th>恢复</th></tr>
          <tr><td>Undo logging</td><td>&lt;T,X,old&gt;</td><td>数据写盘后才能 commit</td><td>未提交事务从后往前 Undo</td></tr>
          <tr><td>Redo logging</td><td>&lt;T,X,new&gt;</td><td>commit 日志先落盘，数据可之后写</td><td>已提交事务从前往后 Redo</td></tr>
          <tr><td>Undo/Redo logging</td><td>&lt;T,X,old,new&gt;</td><td>WAL：Output 前日志先落盘；Output 可在 commit 前后</td><td>未提交 Undo，已提交 Redo</td></tr>
        </table>
        <h3>How：nonquiescent checkpoint <span data-slides="rec-4"></span></h3>
        <p>&lt;START CKPT(T1,...,Tn)&gt; 表示检查点开始时仍活跃的事务。若找到匹配的 &lt;END CKPT&gt;，则 START CKPT 之前、且不在活跃集合中的事务可不再扫描；若没有 END CKPT，不能放心跳过 START CKPT 之前日志。</p>
        <p>恢复步骤：确定 committed/unfinished 集合；从后往前 Undo 未完成事务到必要边界；从 START CKPT 往后 Redo 已提交事务；最后写 abort 记录。</p>
        <h3>What：冲突可串行化 <span data-slides="rec-5"></span></h3>
        <p>不同事务、同一数据项、至少一个写，就是冲突。按冲突先后画 precedence graph；无环可串行化，所有拓扑序就是等价串行顺序；有环不可冲突串行化。</p>
        <h3>How：2PL、锁序列与死锁 <span data-slides="rec-6"></span></h3>
        <p>well-formed：读前 S 锁，写前 X 锁，用后解锁。2PL：第一次解锁后不能再加锁。Strict 2PL：写锁通常到提交才释放，避免级联回滚。升级锁只能在增长阶段进行，多个事务同时 S->X 可能死锁。</p>
        <h3>What：多粒度锁和授权 <span data-slides="rec-7"></span><span data-slides="rec-8"></span></h3>
        <p>读叶节点：祖先 IS，目标 S。写叶节点：祖先 IX，目标 X。插入时常需对父节点加 X；删除目标节点 X、祖先意向锁。</p>
        <p>GRANT SELECT, UPDATE(price) ON Sells TO Sally WITH GRANT OPTION 表示 Sally 可继续转授对应权限。REVOKE ... CASCADE 会删掉失去 owner 路径支撑的权限；RESTRICT 若下游已转授则撤销失败。</p>
        {check('2PL 能否保证无死锁？', '不能。2PL 保证冲突可串行化，但事务仍可能循环等待。')}
        """,
        [
            q("Undo logging、Redo logging、Undo/Redo logging 分别记录什么值？", "Undo 记录旧值；Redo 记录新值；Undo/Redo 同时记录旧值和新值。", "不能把三套规则混成一种。", 9),
            q("WAL 的核心要求是什么？", "数据页 Output 前，对应日志必须先写入稳定存储；提交相关日志也要先落盘。", "判断可能磁盘值必须用 WAL。", 8),
            q("日志：<START T1>, <T1,A,0,1>, <START T2>, <T2,B,5,8>, <COMMIT T1>, <T2,A,1,3> 后崩溃。Undo/Redo 集合和最终 A/B？", "T1 已提交 Redo；T2 未提交 Undo。Undo T2: A 回到 1，B 回到 5；Redo T1: A=1。最终 A=1,B=5。", "先列集合，再列每个数据项变化。", 12, "calc"),
            q("没有 END CKPT 时能否跳过 START CKPT 之前日志？", "不能。没有 END CKPT 表示检查点未完成，START CKPT 前修改不一定都已写盘。", "这是近年恢复题常见追问。", 8),
            q("调度 R1(A) W2(A) R2(B) W1(B) 的 precedence graph 边集是什么？是否冲突可串行化？", "A 上 R1(A) 在 W2(A) 前，边 T1->T2；B 上 R2(B) 在 W1(B) 前，边 T2->T1。有环，不可冲突串行化。", "必须写边集，不只写有环。", 10),
            q("给事务 T: R(A), W(B)，写一个 well-formed 且满足 2PL 的锁序列。", "ls(A), r(A), lx(B), w(B), ul(A), ul(B)。第一次 unlock 之后不再加锁。", "读用 S，写用 X，解锁后不能再加锁。", 8),
            q("写叶节点 tuple t 时，多粒度锁路径怎么加？", "根到父节点加 IX，目标 t 加 X。", "读叶节点则祖先 IS，目标 S。", 6),
            q("GRANT ... WITH GRANT OPTION 与普通 GRANT 区别是什么？", "前者允许接收者继续把该权限授予别人；普通 GRANT 只给使用权限。", "授权图题的边传播依赖 grant option。", 6),
            q("REVOKE ... CASCADE 与 RESTRICT 区别是什么？", "CASCADE 删除失去 owner 路径支撑的下游权限；RESTRICT 若存在依赖转授权则撤销失败。", "不要盲删仍有其他 owner 路径的权限。", 8),
        ],
        "recovery",
        "满分 75 分",
        60,
    )

    final_questions = [
        q("【14 分】ER 建模：学生、课程、教师；学生选课有成绩，教师授课有学期。给出关系模式、主键、外键和参照完整性检查。", "Student(sid PK,name,dept); Course(cid PK,title); Teacher(tid PK,name); Enroll(sid FK->Student,cid FK->Course,grade,PK(sid,cid)); Teach(tid FK->Teacher,cid FK->Course,term,PK(tid,cid,term))。插入 Enroll/Teach 检查父表存在；删除 Course 默认 RESTRICT，题目要求时才 CASCADE；sid/cid 属于主键时不适合 SET NULL。", "Data Models 模板题，评分看表/PK/FK/参照动作齐全。", 14, "essay"),
        q("【12 分】SQL 手算：R(A,B)={(1,2),(1,3),(2,2)}，S(B,C)={(2,5),(2,7),(3,9)}。SELECT R.A,COUNT(*),SUM(S.C) FROM R,S WHERE R.B=S.B GROUP BY R.A HAVING COUNT(*)>1 输出？", "连接结果：A=1 对应 C=5,7,9，COUNT=3，SUM=21；A=2 对应 C=5,7，COUNT=2，SUM=12。输出 (1,3,21)、(2,2,12)。", "先连接，再分组，再 HAVING。", 12, "essay"),
        q("【12 分】将 SELECT R.A,S.D FROM R,S WHERE R.C=S.C AND R.B='x' AND S.E=2 写出未优化 RA 和优化 RA。", "未优化：π_{R.A,S.D}(σ_{R.C=S.C AND R.B='x' AND S.E=2}(R×S))。优化：π_{R.A,S.D}(σ_{R.B='x'}(R) ⋈_{R.C=S.C} σ_{S.E=2}(S))。若投影下推，要保留 R.A,R.C,S.C,S.D。", "选择下推、连接替代笛卡尔积、最后投影。", 12, "essay"),
        q("【16 分】范式：R(A,B,C,D,E), F={A->C,B->D,CD->E,E->A}。列所有候选键，并判断 A->C 对 BCNF/3NF。", "B 不在任何 FD 右部，所有候选键必含 B。B+={B,D}；AB+、BC+、BE+ 都能推出 A,B,C,D,E，且删任一属性后不再是超键，所以候选键为 AB、BC、BE。A+={A,C}，A 不是超键，A->C 违反 BCNF；C 是主属性，因此不违反 3NF。", "必须列 all keys 和最小性。", 16, "essay"),
        q("【12 分】查询优化：R 有 1000 行，S 有 2000 行，R.b='x' 后剩 50 行。解释为什么选择下推，并说明投影下推不能丢哪些列。", "先做 R.b='x' 可把参与连接的 R 从 1000 行降到 50 行，减少中间结果和 I/O。投影下推不能丢最终输出列、选择条件列、连接条件列；本题至少保留 R.A、R.C、S.C、S.D。", "解释优化收益和列保留规则。", 12, "essay"),
        q("【14 分】调度 S=R1(A) W2(A) R2(B) W1(B)，画 precedence graph 并判断冲突可串行化。", "A 上 R1(A) 与 W2(A) 冲突，边 T1->T2；B 上 R2(B) 与 W1(B) 冲突，边 T2->T1。图有环 T1<->T2，因此不可冲突可串行化，没有等价串行顺序。", "必须写边集。", 14, "essay"),
        q("【12 分】Undo/Redo 日志：<START T1>, <T1,A,0,1>, <START CKPT(T1,T2)>, <START T2>, <T2,B,5,8>, <COMMIT T1>, <T2,A,1,3> 后崩溃且无 END CKPT。谁 Undo/Redo？最终 A、B？", "已提交事务 T1 Redo，未提交事务 T2 Undo。无 END CKPT，不能跳过 START CKPT 前日志。Undo T2：A 从 3 回 1，B 从 8 回 5；Redo T1：A=1。最终 A=1,B=5。", "近年恢复题同型：先看 checkpoint 是否完整，再列集合。", 12, "essay"),
        q("【8 分】授权：Owner O 将 SELECT ON R WITH GRANT OPTION 授予 A，A 授予 B，O 又直接授予 B；若 O REVOKE SELECT ON R FROM A CASCADE，B 是否保留权限？若用 RESTRICT 呢？", "CASCADE 删除 A 这条授权边及其依赖路径，但 B 仍有 O 直接授权路径，所以 B 保留 SELECT。若 RESTRICT，由于 A 已把权限转授给 B，撤销 A 的授权通常会失败。", "授权图看是否仍有 owner 路径。", 8, "essay"),
    ]
    final_path = os.path.join(OUT_DIR, "99-v2模拟期末测验.html")
    save_test(
        final_questions,
        final_path,
        "数据库系统 v2.0 模拟期末测验",
        "满分 100 分：按近年真题结构组织，提交后显示完整参考答案用于自评",
        120,
    )
    patch_generated_html(final_path)

    answer_body = """
    <h2>模拟期末答案速查</h2>
    <p><span class="kp">先做完模拟卷，再看本页。</span><span class="exp">本页保留完整评分步骤，不只是关键词。</span></p>
    <ol>
      <li><strong>ER（14）：</strong>Student(sid PK,name,dept); Course(cid PK,title); Teacher(tid PK,name); Enroll(sid FK->Student,cid FK->Course,grade,PK(sid,cid)); Teach(tid FK->Teacher,cid FK->Course,term,PK(tid,cid,term))。删除父表默认 RESTRICT；FK 是主键部分时不要 SET NULL。</li>
      <li><strong>SQL 手算（12）：</strong>连接后 A=1 有三行 C=5,7,9，输出 (1,3,21)；A=2 有两行 C=5,7，输出 (2,2,12)。</li>
      <li><strong>SQL/RA（12）：</strong>未优化 π(σ(R×S))；优化后 π_{R.A,S.D}(σ_{R.B='x'}(R) ⋈_{R.C=S.C} σ_{S.E=2}(S))；投影下推保留连接列。</li>
      <li><strong>范式（16）：</strong>B 必含；候选键 AB、BC、BE；A+={A,C}，A 非超键，A->C 违反 BCNF；C 是主属性，不违反 3NF。</li>
      <li><strong>查询优化（12）：</strong>选择下推把 R 从 1000 降到 50；投影保留输出列、选择列、连接列。</li>
      <li><strong>并发（14）：</strong>A 上 T1->T2，B 上 T2->T1，有环，不可冲突可串行化。</li>
      <li><strong>恢复（12）：</strong>无 END CKPT 不能跳过前日志；Redo={T1}，Undo={T2}；最终 A=1,B=5。</li>
      <li><strong>授权（8）：</strong>CASCADE 撤销 A 路径，但 B 仍有 O 直接路径所以保留；RESTRICT 因 A 已转授通常撤销失败。</li>
    </ol>
    """
    answer_path = os.path.join(OUT_DIR, "99-v2模拟期末答案速查.html")
    save_knowledge_html(dedent(answer_body), answer_path, "v2.0 模拟期末答案速查")
    patch_generated_html(answer_path)

    readme = """# ExamPass v2.0 优化版数据库复习包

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
"""
    with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)


if __name__ == "__main__":
    build()
