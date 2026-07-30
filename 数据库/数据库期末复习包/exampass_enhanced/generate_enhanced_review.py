import os
import sys
from textwrap import dedent


PROJECT = "/Users/peng/Claude-sources/ExamPass-Assistant"
OUT_DIR = "/Users/peng/大二下/数据库/期末复习输出/exampass_enhanced"

sys.path.insert(0, os.path.join(PROJECT, "scripts"))
from template_engine import save_knowledge_html, save_test


def img(name, caption):
    return (
        '<figure style="margin:1.2em 0;padding:1em;border:1px solid #e8decf;'
        'border-radius:8px;background:#fffaf1">'
        f'<img src="assets/{name}" alt="{caption}" '
        'style="max-width:100%;height:auto;display:block;margin:auto">'
        f'<figcaption style="text-align:center;color:#7a6a55;margin-top:.6em">{caption}</figcaption>'
        '</figure>'
    )


def kp(text):
    return f'<span class="kp">{text}</span>'


def exp(text):
    return f'<span class="exp">{text}</span>'


def page(title, body, filename):
    save_knowledge_html(dedent(body), os.path.join(OUT_DIR, filename), title)


def quiz(title, subtitle, questions, filename, minutes=30):
    save_test(questions, os.path.join(OUT_DIR, filename), title, subtitle, minutes)


def write_readme():
    content = """# ExamPass 增强版数据库期末复习包

使用资源：

- ExamPass Assistant 项目：`/Users/peng/Claude-sources/ExamPass-Assistant`
- 新版课件提取 bundle：`/Users/peng/大二下/数据库/课件-新版/.epa_work`
- 近年真题与样题提取文本：`/Users/peng/大二下/数据库/笔试真题/.epa_work`
- 图文笔记素材：`/Users/peng/college-sources/2-DBMS-note`

推荐学习顺序：

1. `00-整体认知链路.html`
2. `01-ER与关系模型-学习节点.html` -> `01-ER与关系模型-章节测验.html`
3. `02-SQL与关系代数-学习节点.html` -> `02-SQL与关系代数-章节测验.html`
4. `03-范式与分解-学习节点.html` -> `03-范式与分解-章节测验.html`
5. `04-查询处理与优化-学习节点.html` -> `04-查询处理与优化-章节测验.html`
6. `05-崩溃恢复-学习节点.html` -> `05-崩溃恢复-章节测验.html`
7. `06-并发控制与授权-学习节点.html` -> `06-并发控制与授权-章节测验.html`
8. `99-模拟期末测验.html`
9. `99-模拟期末答案速查.html`

说明：HTML 页面可直接浏览器打开，章节测验与模拟卷支持交互批改。图片已复制到 `assets/`，不依赖原笔记目录。
"""
    with open(os.path.join(OUT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(content)


def build_pages():
    page(
        "数据库系统期末复习：整体认知链路",
        f"""
        <h2>0. 这门课到底在考什么</h2>
        <p>{kp('数据库系统期末卷不是按课件平均出题，而是围绕一条主线：现实世界如何被建模为关系，关系如何被查询、优化，并在并发和故障下保持正确。')}{exp('用这条线复习，比逐页背 PPT 更稳。近年卷面反复出现 ER/关系模式、SQL/关系代数、范式、并发控制、Undo/Redo 恢复。')}</p>
        {img('DBMS.png', 'DBMS 在应用、数据模型、存储与事务之间承担中间层')}
        {img('DataIndependence01.png', '三级模式与数据独立性：外模式、概念模式、内模式')}

        <h2>1. 整体认知链路</h2>
        <h3>链路 A：从现实问题到关系表 <span class="tag tag-must">必考</span></h3>
        <p>{kp('现实世界对象 -> ER 图 -> 关系模式 -> 主键/外键/约束。')}{exp('考试会给一个 ER 图，让你列关系表、属性、主键、外键、参照表；还会问插入/删除时参照完整性怎么检查。')}</p>
        <ol>
          <li>识别实体、属性、联系、ISA、弱实体。</li>
          <li>根据联系基数决定外键放在哪里。</li>
          <li>把多对多联系单独成表。</li>
          <li>用主键、外键、唯一约束把语义固定下来。</li>
        </ol>

        <h3>链路 B：从关系表到查询答案 <span class="tag tag-must">必考</span></h3>
        <p>{kp('SQL 查询的逻辑顺序是 FROM -> WHERE -> GROUP BY -> HAVING -> SELECT。')}{exp('连接手算题一定要先列中间表，再分组聚集；SQL 转关系代数时，先写原始表达式，再做选择下推和投影下推。')}</p>

        <h3>链路 C：从坏表到好表 <span class="tag tag-must">必考</span></h3>
        <p>{kp('坏设计会产生冗余、更新异常、插入异常、删除异常；范式理论就是用函数依赖把表拆得更合理。')}{exp('闭包、候选键、3NF、BCNF、无损连接、保持依赖，是同一套工具链。')}</p>
        {img('DesignPath.png', '模式设计从冗余表走向更合理的关系分解')}

        <h3>链路 D：从声明式 SQL 到物理执行 <span class="tag tag-key">重点</span></h3>
        <p>{kp('SQL 说“要什么”，查询处理器决定“怎么拿”。')}{exp('parse tree -> logical query plan -> improved logical plan -> physical plans -> cost estimation -> chosen plan。优化策略本质是减少中间结果和 I/O。')}</p>

        <h3>链路 E：从正确执行到故障恢复 <span class="tag tag-must">必考</span></h3>
        <p>{kp('事务用 ACID 保证正确性；恢复系统用日志保证崩溃后能 Undo 未提交、Redo 已提交。')}{exp('真题喜欢给 Undo/Redo 日志和 checkpoint，让你判断 Redo 集、Undo 集、磁盘可能值、恢复后最终值。')}</p>
        {img('崩溃回复的方法.png', '崩溃恢复方法总览')}

        <h3>链路 F：从串行正确到并发正确 <span class="tag tag-must">必考</span></h3>
        <p>{kp('并发控制的目标是让交错执行的调度等价于某个串行调度。')}{exp('冲突可串行化靠优先图判定；DBMS 常用锁协议强制产生可串行化调度。')}</p>

        <h2>2. 推荐学习节奏</h2>
        <table>
          <tr><th>顺序</th><th>内容</th><th>产出</th></tr>
          <tr><td>1</td><td>整体认知链路</td><td>知道每章在解决什么问题</td></tr>
          <tr><td>2</td><td>ER 与关系模型</td><td>能把 ER 图转表，写主键外键</td></tr>
          <tr><td>3</td><td>SQL 与关系代数</td><td>能手算连接聚集，写 SQL/代数</td></tr>
          <tr><td>4</td><td>范式与分解</td><td>能算闭包、键、3NF/BCNF、无损</td></tr>
          <tr><td>5</td><td>查询处理与优化</td><td>能说明逻辑计划和优化策略</td></tr>
          <tr><td>6</td><td>崩溃恢复</td><td>能做 Undo/Redo/checkpoint 题</td></tr>
          <tr><td>7</td><td>并发控制与授权</td><td>能画优先图、补 2PL、判死锁、做授权图</td></tr>
          <tr><td>8</td><td>模拟期末</td><td>按 100 分卷查漏补缺</td></tr>
        </table>
        """,
        "00-整体认知链路.html",
    )

    page(
        "ER 与关系模型：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('把现实对象建成关系表，并能说明主键、外键和参照完整性。')}{exp('近年 Question 1 基本都在考这个：给 ER 图，转 3NF 关系模式，写建表 SQL，再问哪些 insert/delete 会破坏外键。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：ER 基本元素 <span class="tag tag-key">重点</span></h3>
        <p>{kp('实体集是矩形，属性是椭圆，联系是菱形，子类是 ISA，弱实体是双线矩形。')}{exp('关系也可以有属性；不要把联系属性误放到实体表里。')}</p>
        {img('manytomany.png', '多对多联系：通常需要单独变成联系表')}
        {img('weakEntity.png', '弱实体：自己的部分键 + 所依赖实体的键共同确定')}

        <h3>节点 2：联系基数决定外键位置 <span class="tag tag-must">必考</span></h3>
        <p>{kp('1:N 把 1 端主键放到 N 端；M:N 单独成表；1:1 可任选一端放外键但要加唯一性。')}{exp('如果联系本身有属性，就放进联系表；如果是 ISA，子类表主键同时外键引用父类。')}</p>
        {img('ERtoRelation.png', 'ER 图转关系模式的常见路径')}

        <h3>节点 3：参照完整性检查模板 <span class="tag tag-must">必考</span></h3>
        <p>{kp('插入子表检查父表存在；删除父表要禁止、级联或置 NULL。')}{exp('真题会给 On insert(研究生)、On delete(课程) 这种填空，按父子表关系套模板即可。')}</p>
        <blockquote>易错：删除子表一般不会造成外键悬空；删除父表才会让子表引用失效。</blockquote>
        """,
        "01-ER与关系模型-学习节点.html",
    )

    page(
        "SQL 与关系代数：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('会写 SQL、会手算 SQL、会把 SQL 和关系代数互相翻译。')}{exp('近年卷中连接语义和 SQL/关系代数通常合计 24 分左右，是最稳定的拿分区。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：SQL 查询逻辑顺序 <span class="tag tag-must">必考</span></h3>
        <p>{kp('FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY。')}{exp('WHERE 过滤行，HAVING 过滤组；COUNT/SUM/AVG 等聚集条件通常在 HAVING。')}</p>
        {img('聚合分组.png', '关系代数中的分组聚合，与 SQL GROUP BY/HAVING 对应')}

        <h3>节点 2：JOIN 类型 <span class="tag tag-key">重点</span></h3>
        <p>{kp('INNER JOIN 只保留匹配行；LEFT JOIN 保留左表全部行，右表无匹配则补 NULL。')}{exp('自然连接会按同名属性自动等值连接，并只保留一份同名列；内连接用 ON 明确条件。')}</p>
        {img('img_inner_join.png', 'INNER JOIN：只保留两边匹配部分')}
        {img('img_left_join.png', 'LEFT JOIN：保留左表全部行')}

        <h3>节点 3：关系代数最小工具箱 <span class="tag tag-must">必考</span></h3>
        <p>{kp('选择 σ 过滤行，投影 π 选择列，连接 ⋈ 合并相关元组，差集 - 表达“没有/不在”。')}{exp('SQL 转代数时，先写 FROM 的笛卡尔积或连接，再下推 WHERE 条件，最后投影 SELECT 列。')}</p>
        {img('代数-选择.png', '选择：按条件筛行')}
        {img('代数-投影.png', '投影：保留列并去重')}
        {img('代数-条件连接.png', '条件连接：笛卡尔积后按条件筛选')}
        {img('除法.png', '除法：常用于“选出满足所有要求的对象”')}
        """,
        "02-SQL与关系代数-学习节点.html",
    )

    page(
        "范式与分解：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('会用函数依赖分析关系模式，完成闭包、候选键、3NF/BCNF、无损连接、保持依赖。')}{exp('这是近年大题固定核心，通常 15 分，还有简答题会继续追问无损分解和多值依赖。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：属性闭包与候选键 <span class="tag tag-must">必考</span></h3>
        <p>{kp('从 X 出发，反复用左部已满足的 FD 扩张属性集合，直到不再增长。')}{exp('闭包能判断超键、FD 蕴含，也是找候选键的核心步骤。')}</p>
        <blockquote>易错：不在任何 FD 右边出现的属性，通常必须在候选键中；但最终仍要用闭包验证。</blockquote>

        <h3>节点 2：BCNF 与 3NF <span class="tag tag-must">必考</span></h3>
        <p>{kp('BCNF：每条非平凡 FD 的左部必须是超键。3NF：左部是超键，或右部是主属性。')}{exp('BCNF 更严格，能减少冗余但可能不保持依赖；3NF 通常能保持依赖。')}</p>
        {img('无损分解.png', '分解必须保证无损连接')}
        {img('三范式分解算法.png', '3NF 分解算法：兼顾无损与保持依赖')}
        {img('极小函数依赖集.png', '极小函数依赖集：3NF 综合算法的输入')}
        {img('判断无损分解.png', '判断无损连接的表格算法')}

        <h3>节点 3：多值依赖与 4NF <span class="tag tag-key">重点</span></h3>
        <p>{kp('多值依赖 X ->-> Y 表示给定 X 后，Y 的取值集合与其他属性可以独立组合。')}{exp('4NF 要求每个非平凡 MVD 的左部都是超键，用来消除 BCNF 仍处理不了的组合冗余。')}</p>
        {img('多值依赖.png', '多值依赖：同一 X 下的属性组合需要成对出现')}
        """,
        "03-范式与分解-学习节点.html",
    )

    page(
        "查询处理与优化：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('理解 SQL 从文本到执行计划的路径，并能说出基本优化策略。')}{exp('这一章笔试通常不是最大题，但会在 SQL 转关系代数优化、简答题和选择题里出现。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：查询处理流水线 <span class="tag tag-key">重点</span></h3>
        <p>{kp('SQL -> parse tree -> logical query plan -> improved logical plan -> physical plans -> cost estimation -> chosen plan。')}{exp('逻辑计划是关系代数层面的“做什么”，物理计划是算子层面的“怎么做”。')}</p>

        <h3>节点 2：逻辑优化 <span class="tag tag-key">重点</span></h3>
        <p>{kp('选择下推、投影下推、把笛卡尔积加选择改写为连接、先做选择性强的操作。')}{exp('优化不改变答案，只减少中间结果和 I/O。考试问“是否可以进一步优化”时，就写这些策略并给出改写式。')}</p>

        <h3>节点 3：物理优化 <span class="tag tag-info">了解</span></h3>
        <p>{kp('同一个逻辑 join 可以用 nested-loop、sort-merge、hash join 或索引 join。')}{exp('优化器依赖统计信息估计选择率、结果大小、I/O 成本和 CPU 成本。')}</p>
        <blockquote>易错：逻辑等价不代表代价相同。关系代数化简题要说明“为什么更快”：更早过滤、更少列、更小中间表。</blockquote>
        """,
        "04-查询处理与优化-学习节点.html",
    )

    page(
        "崩溃恢复：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('用日志保证事务的原子性和持久性，崩溃后知道谁要 Undo、谁要 Redo。')}{exp('真题固定给 Undo/Redo logging + nonquiescent checkpointing，问可能落盘值、恢复集合、恢复后值。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：ACID 与日志直觉 <span class="tag tag-key">重点</span></h3>
        <p>{kp('所有更新先在内存发生，日志记录让系统在崩溃后补救。')}{exp('Undo 维护原子性，Redo 维护持久性。')}</p>
        {img('崩溃回复的方法.png', '崩溃恢复总览')}

        <h3>节点 2：Undo / Redo / Undo-Redo <span class="tag tag-must">必考</span></h3>
        <p>{kp('Undo 日志保存旧值；Redo 日志保存新值；Undo/Redo 日志保存旧值和新值。')}{exp('真题记录 <T,X,v,w>，v 是旧值，w 是新值。未提交事务用 v 回滚，已提交事务用 w 重做。')}</p>
        {img('Undo方法.png', 'Undo logging：未完成事务从后往前恢复旧值')}
        {img('Redo方法.png', 'Redo logging：已提交事务从前往后重做新值')}

        <h3>节点 3：Checkpoint <span class="tag tag-must">必考</span></h3>
        <p>{kp('非静止检查点用 <START CKPT(active)> 和 <END CKPT> 标记。')}{exp('有 END CKPT，说明 START CKPT 之前应写盘的修改已处理；没有 END CKPT，则不能放心截断前面的历史。')}</p>
        {img('checkpoint方法.png', 'checkpoint：减少恢复扫描范围')}
        <blockquote>易错：问“崩溃瞬间磁盘可能值”和“恢复完成后值”不是同一题。前者不唯一，后者按 Undo/Redo 得到确定答案。</blockquote>
        """,
        "05-崩溃恢复-学习节点.html",
    )

    page(
        "并发控制与授权：学习节点",
        f"""
        <h2>1. 本章目标</h2>
        <p>{kp('让交错执行的事务仍等价于某个串行执行，并能解释授权级联撤销。')}{exp('近年并发控制 16 分，简答里还常考多粒度锁和 GRANT/REVOKE 授权图。')}</p>

        <h2>2. 学习节点</h2>
        <h3>节点 1：冲突可串行化 <span class="tag tag-must">必考</span></h3>
        <p>{kp('不同事务、同一数据项、至少一个写，就是冲突。')}{exp('按冲突先后画 precedence graph；无环可串行化，有环不可冲突串行化。')}</p>
        {img('串行调度.png', '串行调度：可串行化调度的参照对象')}

        <h3>节点 2：两段锁与死锁 <span class="tag tag-must">必考</span></h3>
        <p>{kp('2PL：增长阶段只加锁，收缩阶段只解锁。')}{exp('它保证冲突可串行化，但不保证无死锁；一次封锁法和顺序封锁法可预防死锁。')}</p>
        {img('升级锁导致的死锁例子.png', '读锁升级为写锁时可能出现死锁')}

        <h3>节点 3：多粒度锁 <span class="tag tag-key">重点</span></h3>
        <p>{kp('读叶子：祖先 IS，目标 S；写叶子：祖先 IX，目标 X。')}{exp('判断能不能同时加锁，要查意向锁兼容矩阵。')}</p>
        {img('意向锁的兼容矩阵.png', '意向锁兼容矩阵')}

        <h3>节点 4：授权图 <span class="tag tag-key">重点</span></h3>
        <p>{kp('WITH GRANT OPTION 允许继续授权；REVOKE ... CASCADE 会删除依赖该授权路径的下游权限。')}{exp('做题时画用户权限图，检查每个权限节点是否还有从 owner 出发的合法路径。')}</p>
        {img('anGrantDiagramExample.png', '授权图：判断权限传播和级联回收')}
        """,
        "06-并发控制与授权-学习节点.html",
    )


def q(question, answer, explanation, points=4, qtype="short", options=None, pitfall=""):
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


def build_quizzes():
    quiz("ER 与关系模型章节测验", "满分 40 分：完成后再进入 SQL 与关系代数", [
        q("多对多联系转换为关系模式时，应该如何处理？", "单独建立联系关系，包含两端实体主键作为外键；通常用这些外键组成联合主键；联系自身属性也放入该关系。", "M:N 无法只靠在一侧放外键表达，否则会丢失多重匹配。", 8),
        q("弱实体集合的主键由什么构成？", "依赖实体的主键 + 弱实体自己的部分键。", "弱实体自身属性不足以唯一标识实例，需要支持联系中一方实体的键。", 6),
        q("插入子表元组时，外键约束主要检查什么？", "被引用的父表元组是否存在。", "子表外键值必须能在父表主键/候选键中找到匹配。", 6),
        q("ISA/子类关系转表时，常见做法是什么？", "父类一张表，子类各一张表；子类表主键同时作为外键引用父类表。", "公共属性放父类，子类只放特殊属性。", 8),
        q("删除父表元组时，常见三种外键处理策略是什么？", "禁止删除、级联删除子表、子表外键置 NULL。", "这三种分别对应 restrict/no action、cascade、set null。", 6),
        q("ER 图中联系自带属性，应放在哪里？", "放在表示该联系的关系表中。", "尤其是 M:N 联系，联系属性不能随便放到某一端实体表。", 6),
    ], "01-ER与关系模型-章节测验.html", 25)

    quiz("SQL 与关系代数章节测验", "满分 50 分：重点练手算与互译", [
        q("SQL 查询的逻辑处理顺序是什么？", "FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY。", "按这个顺序手算可避免把 HAVING 当 WHERE。", 8),
        q("WHERE 与 HAVING 的区别是什么？", "WHERE 在分组前过滤行；HAVING 在分组后过滤组，常含聚集函数条件。", "聚集条件如 COUNT(*) > 3 不能放在 WHERE。", 8),
        q("自然连接与内连接的关键区别是什么？", "自然连接自动按同名属性等值连接并只保留一份同名列；内连接用 ON 明确连接条件，通常保留两边列。", "自然连接依赖列名，列名不合预期时很危险。", 8),
        q("把 SELECT A FROM R,S WHERE R.B=S.B AND R.C=5 转成优化后的关系代数。", "π_A(σ_{R.C=5}(R) ⋈_{R.B=S.B} S)", "先把选择 R.C=5 下推到 R，再与 S 连接，最后投影 A。", 10),
        q("关系代数中投影 π 会不会去重？", "会。", "关系模型默认是集合语义，投影后重复元组会合并。", 4),
        q("除法运算常表达什么语义？", "满足所有条件/覆盖所有对象，例如选出选修了所有必修课的学生。", "看到“所有”“全部”时优先考虑除法或 NOT EXISTS 双重否定。", 6),
        q("LEFT JOIN 中右表无匹配时，右表列取什么值？", "NULL。", "LEFT JOIN 保留左表所有行。", 6),
    ], "02-SQL与关系代数-章节测验.html", 35)

    quiz("范式与分解章节测验", "满分 60 分：这是笔试核心大题区", [
        q("属性闭包 X+ 的算法是什么？", "从 X 开始，反复使用左部已包含在当前集合中的 FD，把右部加入，直到不再增长。", "闭包用于判断超键、FD 蕴含和候选键。", 8),
        q("候选键和超键的区别是什么？", "超键能推出全部属性；候选键是最小超键，去掉任一属性后不再能推出全部属性。", "不能把任意超键直接当候选键。", 8),
        q("BCNF 的判定条件是什么？", "每个非平凡 FD X->A 中，X 都必须是超键。", "BCNF 不接受 3NF 中“右部为主属性”的放松条件。", 8),
        q("3NF 中 X->A 不违例的条件有哪些？", "X 是超键，或 A 是主属性。", "主属性指出现在某个候选键中的属性。", 8),
        q("BCNF 分解和 3NF 分解的典型差异是什么？", "BCNF 分解通常无损但可能不保持依赖；3NF 分解通常能做到无损且保持依赖。", "所以真题会问两者优劣。", 8),
        q("无损连接分解的含义是什么？", "分解后的关系自然连接能恢复原关系，不产生伪元组也不丢元组。", "无损是分解的底线。", 6),
        q("4NF 要解决什么问题？", "解决 BCNF 仍可能存在的多值依赖冗余；要求每个非平凡 MVD X->->Y 的 X 是超键。", "MVD 不能按 FD 那样随意拆右部。", 8),
        q("如果某属性从不出现在任何 FD 右部，它对候选键有什么启发？", "它通常必须出现在每个候选键中。", "这是启发式筛选，最终还要用闭包验证。", 6),
    ], "03-范式与分解-章节测验.html", 45)

    quiz("查询处理与优化章节测验", "满分 36 分：主练解释题", [
        q("查询处理从 SQL 到最终执行大致经过哪些阶段？", "SQL -> parse tree -> logical query plan -> improved logical plan -> physical plans -> cost estimation -> chosen plan。", "逻辑计划决定做什么，物理计划决定怎么做。", 10),
        q("选择下推为什么能优化查询？", "它尽早过滤不需要的行，减少后续连接和聚集的中间结果大小。", "中间结果越小，I/O 和 CPU 成本通常越低。", 8),
        q("投影下推为什么有用？", "它尽早去掉不需要的列，减少中间元组宽度。", "列少了，排序、连接、传输成本都可能下降。", 6),
        q("逻辑等价和物理代价是否一定相同？为什么？", "不一定。相同逻辑结果可以由不同物理算子实现，扫描方式、连接算法、索引使用都会影响代价。", "优化器就是在等价计划中选低成本方案。", 8),
        q("把笛卡尔积加选择改写为连接的意义是什么？", "表达更直接，也让优化器识别 join 条件，避免生成过大的笛卡尔积中间结果。", "这是 SQL 转代数优化的常见得分点。", 4),
    ], "04-查询处理与优化-章节测验.html", 25)

    quiz("崩溃恢复章节测验", "满分 50 分：Undo/Redo 必刷", [
        q("<T,X,v,w> 中 v 和 w 分别表示什么？", "v 是旧值，w 是新值。", "Undo 用旧值，Redo 用新值。", 6),
        q("Undo/Redo 恢复中，哪些事务需要 Redo？哪些需要 Undo？", "已提交事务需要 Redo；崩溃时未提交事务需要 Undo。", "Redo 从前往后，Undo 从后往前。", 8),
        q("WAL 原则是什么？", "数据页写盘前，对应日志先写盘；commit 返回前，commit 日志先写盘。", "没有 WAL，崩溃后可能既不能撤销也不能重做。", 8),
        q("非静止 checkpoint 中 <START CKPT(T1,T2)> 表示什么？", "开始检查点时 T1、T2 仍处于活跃状态。", "恢复扫描时这些事务即使在 checkpoint 前开始，也需要继续跟踪。", 6),
        q("如果出现 <START CKPT(...)> 但没有对应 <END CKPT>，能否放心认为 checkpoint 前修改都已写盘？", "不能。", "没有 END CKPT 说明检查点未完成，不能用它安全缩短历史。", 6),
        q("为什么崩溃瞬间磁盘可能值和恢复完成后值不同？", "崩溃瞬间哪些脏页已写盘不确定，所以可能值不唯一；恢复完成后按 Undo/Redo 规则得到确定值。", "真题常分开问，不能混答。", 8),
        q("Undo 恢复为什么从后往前？", "因为要按与执行相反的顺序撤销未提交事务，避免后写覆盖先写造成错误状态。", "Redo 则按日志顺序从前往后重做。", 8),
    ], "05-崩溃恢复-章节测验.html", 35)

    quiz("并发控制与授权章节测验", "满分 54 分：并发大题 + 简答高频", [
        q("两个操作冲突需要满足哪三个条件？", "不同事务；访问同一数据项；至少一个是写操作。", "同一事务内部操作不用于事务间优先图加边。", 6),
        q("如何用优先图判断冲突可串行化？", "每个事务一个节点，按冲突操作先后加边；图无环则冲突可串行化，有环则不可冲突串行化。", "无环图的拓扑序就是等价串行顺序。", 8),
        q("两段锁协议是什么？", "事务先进入增长阶段只加锁不解锁，再进入收缩阶段只解锁不加锁。", "满足 2PL 的 well-formed 事务产生冲突可串行化调度。", 8),
        q("2PL 是否能保证无死锁？", "不能。", "2PL 保证冲突可串行化，不保证不会循环等待。", 4),
        q("写一个叶节点时，多粒度锁应该如何加？", "对路径祖先加 IX，对目标节点加 X。", "读叶节点则通常祖先 IS、目标 S。", 8),
        q("升级读锁为写锁为什么可能导致死锁？", "多个事务都持有读锁并同时等待对方释放读锁以升级为写锁，会形成循环等待。", "更新锁可缓解这种升级死锁。", 8),
        q("WITH GRANT OPTION 的含义是什么？", "被授权者不仅拥有权限，还可以把该权限继续授权给别人。", "普通 GRANT 不带该选项时不能继续传播。", 6),
        q("REVOKE ... CASCADE 在授权图中如何处理？", "删除对应授权边，并级联删除所有不再有 owner 路径支持的下游权限。", "如果还有另一条合法授权路径，权限保留。", 6),
    ], "06-并发控制与授权-章节测验.html", 40)

    final_questions = [
        q("【16 分】ER 建模：某系统有学生 Student(sid,name,dept)、课程 Course(cid,title)、教师 Teacher(tid,name)，学生选课有成绩 grade，教师授课有学期 term。请给出关系模式、主键、外键，并说明插入选课记录和删除课程记录时的参照完整性检查。", "Student(sid PK,name,dept); Course(cid PK,title); Teacher(tid PK,name); Enroll(sid FK->Student.sid,cid FK->Course.cid,grade, PK(sid,cid)); Teach(tid FK->Teacher.tid,cid FK->Course.cid,term, PK(tid,cid,term)). 插入 Enroll 要检查 Student 与 Course 均存在；删除 Course 要禁止、级联删除 Enroll/Teach，或将相关外键置 NULL（若允许 NULL）。", "对应近年 Data Models 大题：表、属性、主键、外键、参照动作必须说完整。", 16, "essay"),
        q("【12 分】连接手算：R(A,B)={(1,2),(1,3),(2,2)}，S(B,C)={(2,5),(2,7),(3,9)}。执行 SELECT R.A, COUNT(*), SUM(S.C) FROM R,S WHERE R.B=S.B GROUP BY R.A HAVING COUNT(*)>1; 输出什么？", "A=1: 匹配 (1,2) 与 S 中 B=2 的两行，(1,3) 与 S 中 B=3 的一行，共 3 行，SUM=5+7+9=21；A=2: 匹配 B=2 两行，共 2 行，SUM=12。两组 COUNT 都 >1，因此输出 (1,3,21) 与 (2,2,12)。", "先列连接结果，再分组，再 HAVING。", 12, "calc"),
        q("【15 分】范式：R(A,B,C,D,E)，FD={A->C, B->D, CD->E, E->A}。说明如何求候选键，并判断 FD A->C 是否违反 BCNF。", "求键需算闭包。A+={A,C}，不能推出全部；B+={B,D}；CD+={C,D,E,A}；BE+ 可推出 B,D,E,A,C，为超键；AB+ 可推出 A,B,C,D,E，也是超键，需检查最小性。A->C 中 A 不是超键，且为非平凡 FD，因此违反 BCNF。", "答案重点是展示闭包过程；候选键完整列表可继续系统枚举。", 15, "essay"),
        q("【12 分】SQL/代数优化：将 SELECT R.A,S.D FROM R,S WHERE R.C=S.C AND R.B='x' AND S.E=2 转为优化后的关系代数，并说明优化策略。", "π_{R.A,S.D}(σ_{R.B='x'}(R) ⋈_{R.C=S.C} σ_{S.E=2}(S))。策略：选择下推先过滤 R 和 S，再连接，最后投影需要列；避免先构造大的 R×S。", "这是近年简答/SQL 转代数常考模板。", 12, "short"),
        q("【16 分】并发：调度 S=R1(A) W2(A) R2(B) W1(B)。画优先图并判断是否冲突可串行化。", "A 上 R1(A) 在 W2(A) 前，产生 T1->T2；B 上 R2(B) 在 W1(B) 前，产生 T2->T1。优先图有环，因此不可冲突可串行化。", "不同事务、同一数据项、至少一个写即冲突。", 16, "short"),
        q("【14 分】恢复：日志 <START T1>, <T1,A,0,1>, <START T2>, <T2,B,5,8>, <COMMIT T1>, <T2,A,1,3> 后崩溃。Undo/Redo 恢复中谁 Redo，谁 Undo？恢复后 A、B 应是多少？", "T1 已提交，需要 Redo；T2 未提交，需要 Undo。Redo T1 使 A=1；Undo T2：<T2,A,1,3> 把 A 恢复为 1，<T2,B,5,8> 把 B 恢复为 5。最终 A=1，B=5。", "Undo 未提交用旧值，Redo 已提交用新值。", 14, "short"),
        q("【15 分】简答：说明 2PL、死锁、多粒度锁、授权图四者中各自最容易丢分的一点。", "2PL 保证冲突可串行化但不保证无死锁；死锁来自循环等待，可用一次封锁/顺序封锁预防；多粒度锁写叶节点要祖先 IX、目标 X，读叶节点祖先 IS、目标 S；授权图中 CASCADE 只删除失去 owner 路径支撑的权限，若存在其他合法路径则保留。", "这是 Question 7 风格的综合简答。", 15, "essay"),
    ]
    quiz("数据库系统模拟期末测验", "满分 100 分：按近年卷面结构组织", final_questions, "99-模拟期末测验.html", 120)

    page(
        "模拟期末答案速查",
        """
        <h2>使用方式</h2>
        <p><span class="kp">先独立完成 `99-模拟期末测验.html`，再看本页。</span><span class="exp">本页只保留评分点和解题顺序，便于最后一天快速复盘。</span></p>
        <h2>评分点总览</h2>
        <table>
          <tr><th>题号</th><th>分值</th><th>评分点</th></tr>
          <tr><td>1</td><td>16</td><td>实体表、联系表、主键、外键、参照动作齐全。</td></tr>
          <tr><td>2</td><td>12</td><td>先列连接行，再分组聚集，再 HAVING。</td></tr>
          <tr><td>3</td><td>15</td><td>闭包过程、候选键最小性、BCNF 违例判断。</td></tr>
          <tr><td>4</td><td>12</td><td>选择下推、连接改写、最终投影。</td></tr>
          <tr><td>5</td><td>16</td><td>冲突边 T1->T2 与 T2->T1，图有环。</td></tr>
          <tr><td>6</td><td>14</td><td>T1 Redo，T2 Undo；最终 A=1，B=5。</td></tr>
          <tr><td>7</td><td>15</td><td>2PL 不防死锁、多粒度锁路径规则、授权图路径保留。</td></tr>
        </table>
        <h2>临考口令</h2>
        <p><span class="kp">ER 写全表；SQL 先中间表；范式先闭包；并发先画图；恢复分清 Undo/Redo；授权看 owner 路径。</span></p>
        """,
        "99-模拟期末答案速查.html",
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    write_readme()
    build_pages()
    build_quizzes()


if __name__ == "__main__":
    main()
