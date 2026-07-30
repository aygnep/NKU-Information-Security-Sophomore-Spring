import os
import sys


PROJECT = "/Users/peng/Claude-sources/ExamPass-Assistant"
OUT_DIR = "/Users/peng/大二下/数据库/期末复习输出"
EPA_DIR = "/Users/peng/大二下/数据库/课件-新版/EPA"

sys.path.insert(0, os.path.join(PROJECT, "scripts"))
from template_engine import save_knowledge_html, save_test


BODY = r"""
<h2>一、真题导向的复习地图</h2>
<p><span class="kp">近年笔试的稳定结构是：ER/关系模式 16 分、连接查询语义 12 分、范式 15 分、关系代数与 SQL 12 分、并发控制 16 分、恢复 14 分、简答 15 分。</span><span class="exp">所以复习顺序不要按课件页数平均分配，而要按「能不能拿分」排序：先做会范式和事务恢复，再补高级 SQL 与查询优化。</span></p>
<h3>1. 最高优先级：范式与分解 <span class="tag tag-must">必考</span></h3>
<p><span class="kp">函数依赖 FD 写作 $X \to Y$，意思是相同的 $X$ 值必定推出相同的 $Y$ 值。</span><span class="exp">考试通常给 $R(A,B,C,D,E)$ 和一组 FD，连续问闭包、候选键、是否违反 3NF/BCNF、分解是否无损与保持依赖。</span></p>
<p><span class="kp">属性闭包 $X^+$ 的算法：从 $X$ 出发，反复找左边已经包含在当前集合里的 FD，把右边加入，直到不再增长。</span><span class="exp">闭包题的关键不是背答案，而是每轮写出新增属性；这样后面判断键和蕴含 FD 都能复用。</span></p>
<p><span class="kp">候选键是能推出全属性且没有冗余属性的最小属性集。</span><span class="exp">做法是先找「从不出现在任何 FD 右边」的属性，它们必须在每个键里；再补少量属性试闭包。</span></p>
<p><span class="kp">BCNF 要求每个非平凡 FD 的左边都是超键；3NF 要求每个非平凡 FD 满足：左边是超键，或右边属性是某个候选键中的主属性。</span><span class="exp">所以 BCNF 更严格，3NF 为了保持依赖会允许少量冗余。</span></p>
<blockquote>易错：看到 $A \to B$ 就说违反 3NF 是不够的。必须先判断 $A$ 是否超键；如果不是，再判断 $B$ 是否主属性。</blockquote>

<h3>2. 最高优先级：并发控制 <span class="tag tag-must">必考</span></h3>
<p><span class="kp">冲突可串行化的判定靠 precedence graph：不同事务、同一数据项、至少一个写操作，就按先后顺序加边。</span><span class="exp">图无环则冲突可串行化，所有拓扑序就是等价串行顺序；有环就不可冲突串行化。</span></p>
<p><span class="kp">两段锁协议 2PL：增长阶段只加锁不解锁，收缩阶段只解锁不加锁。</span><span class="exp">只读元素用 S 锁，读写或写元素用 X 锁；真题会让你给事务序列补 ls/lx/ul。</span></p>
<p><span class="kp">顺序封锁法可以预防死锁：所有事务按统一的数据项顺序申请锁。</span><span class="exp">如果事务各自先拿不同资源再互等，就能构造死锁等待图。</span></p>
<p><span class="kp">多粒度封锁写叶节点时，路径上的祖先加 IX，目标节点加 X；读叶节点时祖先加 IS，目标节点加 S。</span><span class="exp">判断另一个事务能不能加锁，查兼容矩阵：S 与 IX 不兼容，IS 与 IX 兼容，X 与任何非空锁基本不兼容。</span></p>
<blockquote>易错：2PL 保证冲突可串行化，但不保证不会死锁；顺序封锁法/一次封锁法才是常见死锁预防策略。</blockquote>

<h3>3. 最高优先级：Undo/Redo 恢复 <span class="tag tag-must">必考</span></h3>
<p><span class="kp">Undo/Redo 日志记录通常写成 $&lt;T,X,v,w&gt;$，表示事务 $T$ 把 $X$ 从旧值 $v$ 改为新值 $w$。</span><span class="exp">恢复题会给崩溃前日志，问可能落盘值、Redo 集合、Undo 集合和恢复后的最终值。</span></p>
<p><span class="kp">Redo 的对象是已提交事务，Undo 的对象是崩溃时未提交事务。</span><span class="exp">Redo 用新值 $w$ 重放；Undo 用旧值 $v$ 回滚。非静止 checkpoint 出现时，从最近完整 checkpoint 附近开始找活跃事务，不能只看 checkpoint 之后。</span></p>
<p><span class="kp">WAL 原则：数据页写盘前，对应日志必须先写盘；commit 返回前，commit 日志必须写盘。</span><span class="exp">这保证了崩溃后既能撤销未提交修改，也能重做已提交修改。</span></p>
<blockquote>易错：问「崩溃瞬间磁盘可能值」和问「恢复完成后值」不是一回事。前者考虑哪些页可能已经写盘；后者按 Redo/Undo 规则得到确定结果。</blockquote>

<h2>二、SQL 与关系代数</h2>
<h3>4. 连接查询语义 <span class="tag tag-must">必考</span></h3>
<p><span class="kp">SQL 的 FROM 多表默认先做笛卡尔积，再由 WHERE 过滤，再 GROUP BY 分组，再 HAVING 过滤组，最后 SELECT 投影与聚集。</span><span class="exp">真题常给两张小表，让你手算 COUNT、SUM、AVG、MAX 的结果。稳妥做法是先列出连接后的中间表，再分组。</span></p>
<p><span class="kp">COUNT(*) 数行，COUNT(A) 数 A 非 NULL 的行，SUM/AVG 只对非 NULL 值聚集。</span><span class="exp">如果题目没有 NULL，重点就是避免忘记连接产生的重复行。</span></p>
<blockquote>易错：HAVING 是过滤分组后的组，不是过滤原始行；原始行条件写 WHERE。</blockquote>

<h3>5. 关系代数与 SQL 互译 <span class="tag tag-key">重点</span></h3>
<p><span class="kp">选择 $\sigma$ 过滤行，投影 $\pi$ 选择列，连接 $\bowtie$ 把相关元组合并，差集 $-$ 常用于表达「不满足/没有」。</span><span class="exp">把 SQL 转代数时先按 FROM 形成连接，再把 WHERE 条件拆成选择，最后投影 SELECT 列。</span></p>
<p><span class="kp">查询优化的基本策略：选择下推、投影下推、把笛卡尔积加选择改写为连接、先做选择性强的操作。</span><span class="exp">例如 `FROM R,S WHERE R.A=S.A AND R.B='b' AND S.D=5` 可写成先选 $R.B='b'$ 和 $S.D=5$，再连接。</span></p>
<blockquote>易错：自然连接会自动按同名属性等值连接并去掉重复列；普通 theta join 不会自动去重同名列。</blockquote>

<h3>6. 高级 SQL <span class="tag tag-key">重点</span></h3>
<p><span class="kp">修改语句三件套：`INSERT INTO R VALUES (...)`，`DELETE FROM R WHERE condition`，`UPDATE R SET attr=value WHERE condition`。</span><span class="exp">`DELETE FROM R` 清空元组但保留表；`DROP TABLE R` 删除表结构。</span></p>
<p><span class="kp">外键检查：插入子表要检查父表是否存在；删除父表要选择禁止、级联删除或置 NULL。</span><span class="exp">真题会让你写 On insert/On delete 的参照完整性检查。</span></p>
<p><span class="kp">视图是由查询定义的虚表，索引用空间换查询速度，触发器是在事件发生时自动执行的动作，授权图记录权限从谁传给谁。</span><span class="exp">授权题的核心是 `WITH GRANT OPTION` 和 `REVOKE ... CASCADE`：撤销一条授权边后，依赖这条边才能获得的下游权限也会被级联撤销。</span></p>
<blockquote>易错：`UNIQUE` 可以有多个；`PRIMARY KEY` 一张表只有一个且不能为空。MySQL 外键属性名要放在括号里：`FOREIGN KEY (col) REFERENCES T(col)`。</blockquote>

<h2>三、数据库设计</h2>
<h3>7. ER 图到关系模式 <span class="tag tag-must">必考</span></h3>
<p><span class="kp">实体集变关系，属性变列，实体主键变关系主键。</span><span class="exp">弱实体或依赖关系要把拥有者主键并入；多对多联系单独成表，包含两边主键作为外键，通常联合组成主键。</span></p>
<p><span class="kp">一对多联系通常把「一」端主键放进「多」端作为外键；一对一联系可任选一端放外键，但要注意唯一性约束。</span><span class="exp">继承/ISA 的常见做法是父类一张表，子类各一张表，子类主键同时外键引用父类。</span></p>
<blockquote>易错：联系自身带属性时，属性要放在表示联系的表里；不要丢掉外键参照表名及属性。</blockquote>

<h3>8. 设计异常与范式直觉 <span class="tag tag-key">重点</span></h3>
<p><span class="kp">坏设计的三个症状：冗余、更新异常、插入异常、删除异常。</span><span class="exp">如果一个事实被重复存储，修改时可能漏改；如果两个事实绑在一行里，就可能无法单独插入或删除。</span></p>
<p><span class="kp">分解的两个底线：无损连接与保持依赖。</span><span class="exp">无损保证拆完还能拼回原表；保持依赖保证检查约束不必重新大连接。BCNF 分解常无损但可能不保持依赖，3NF 综合算法通常可保持依赖。</span></p>

<h2>四、查询处理与优化</h2>
<h3>9. 从 SQL 到物理计划 <span class="tag tag-key">重点</span></h3>
<p><span class="kp">查询处理流程：SQL 文本 --&gt; parse tree --&gt; logical query plan --&gt; improved logical plan --&gt; physical plans --&gt; cost estimation --&gt; chosen plan。</span><span class="exp">逻辑计划讲「做什么」，物理计划讲「怎么做」，比如同一个 join 可以用 nested-loop、sort-merge 或 hash join。</span></p>
<p><span class="kp">优化器依赖统计信息估计结果大小与代价。</span><span class="exp">如果选择条件很强，应尽早下推；如果有索引，点查/范围查可能比全表扫描便宜。</span></p>
<blockquote>易错：逻辑等价不等于代价相同。考试问优化策略时，要写出「先过滤、少传列、晚做大连接」这类明确动作。</blockquote>

<h2>五、最后三天冲刺安排</h2>
<h3>Day 1：把会算的分拿稳 <span class="tag tag-freq">高频</span></h3>
<p><span class="kp">做 3 套闭包/候选键/3NF/BCNF 分解题，2 套连接查询手算题。</span><span class="exp">每题必须写中间步骤，不要只写最终答案。</span></p>
<h3>Day 2：事务专题 <span class="tag tag-freq">高频</span></h3>
<p><span class="kp">练 precedence graph、2PL 补锁、Undo/Redo 日志恢复。</span><span class="exp">这几类题评分点稳定，最适合临考提分。</span></p>
<h3>Day 3：模板背诵与 SQL 手感 <span class="tag tag-freq">高频</span></h3>
<p><span class="kp">背 ER 转关系规则、外键检查模板、GRANT/REVOKE 级联规则、多粒度锁规则。</span><span class="exp">再手写 6 个 SQL：连接聚集、HAVING、NOT EXISTS、GROUP BY、外键建表、授权撤销。</span></p>
"""


QUESTIONS = [
    {
        "type": "choice",
        "points": 4,
        "question": "判断一个调度是否冲突可串行化，最直接的方法是什么？",
        "options": ["画 precedence graph 并检查是否有环", "统计事务数量是否超过 2 个", "检查每个事务是否只读", "把所有写操作移到最后"],
        "answer": 0,
        "explanation": "对不同事务在同一数据项上的冲突操作按先后加边；图无环则冲突可串行化，拓扑序给出等价串行顺序。",
        "pitfall": "2PL 可以保证冲突可串行化，但题目给定调度时，判定工具仍是 precedence graph。"
    },
    {
        "type": "choice",
        "points": 4,
        "question": "关于 BCNF 与 3NF，下列哪项说法正确？",
        "options": ["3NF 一定消除所有冗余", "BCNF 要求每个非平凡 FD 的左边都是超键", "BCNF 分解一定保持依赖", "3NF 比 BCNF 更严格"],
        "answer": 1,
        "explanation": "BCNF 的条件是所有非平凡函数依赖 X->Y 中，X 必须是超键。BCNF 更严格；它的分解通常无损，但不一定保持依赖。",
        "pitfall": "3NF 允许右边是主属性的例外，因此不如 BCNF 严格。"
    },
    {
        "type": "choice",
        "points": 4,
        "question": "在 Undo/Redo 日志中，记录 <T, X, v, w> 的含义是什么？",
        "options": ["事务 T 读取 X，读到 v 和 w", "事务 T 把 X 从旧值 v 改为新值 w", "事务 T 对 X 加锁，锁模式从 v 变 w", "事务 T 删除 X，备份值为 v 和 w"],
        "answer": 1,
        "explanation": "Undo 需要旧值 v 回滚未提交事务，Redo 需要新值 w 重做已提交事务。",
        "pitfall": "恢复完成值不是崩溃瞬间磁盘可能值；两类问题要分开。"
    },
    {
        "type": "choice",
        "points": 4,
        "question": "把 SQL 查询优化为关系代数时，最常见且有效的策略是哪一组？",
        "options": ["先投影所有列，再做笛卡尔积", "选择下推、投影下推、把选择加笛卡尔积改写为连接", "先做所有连接，最后统一过滤", "删除所有重复条件"],
        "answer": 1,
        "explanation": "选择和投影下推能减少中间结果；连接替代笛卡尔积加选择通常更接近可执行物理计划。",
        "pitfall": "优化不是改变查询结果，而是在逻辑等价前提下降低中间结果和代价。"
    },
    {
        "type": "fill",
        "points": 4,
        "question": "若外键在子表 S 中引用父表 T，插入 S 元组时要检查 ______；删除 T 元组时要选择禁止、级联删除或置 NULL。",
        "answer": "被引用的父表元组是否存在",
        "explanation": "参照完整性要求子表外键值必须能在父表候选键/主键中找到匹配。",
        "pitfall": "删除子表通常不破坏参照完整性；删除父表才可能让子表悬空。"
    },
    {
        "type": "short",
        "points": 8,
        "question": "给定 FD 集合 F，求候选键的一般步骤是什么？",
        "answer": "先找不出现在任何 FD 右部的属性，它们必须包含在候选键中；再对这些属性加少量候选属性求闭包；能推出全部属性且去掉任一属性后不能推出全部属性的最小集合就是候选键。",
        "explanation": "闭包是求键、判断 FD 蕴含、检查范式的共同工具。",
        "pitfall": "不要把超键直接当候选键；候选键必须最小。"
    },
    {
        "type": "short",
        "points": 8,
        "question": "说明两段锁协议与死锁之间的关系。",
        "answer": "两段锁协议要求事务先处于加锁增长阶段，再进入解锁收缩阶段，进入收缩阶段后不能再加锁。它保证冲突可串行化，但不保证无死锁；若多个事务以不同顺序申请资源，仍可能互相等待。顺序封锁法或一次封锁法可用于预防死锁。",
        "explanation": "真题常把补锁、构造一个冲突可串行化调度、判断死锁放在同一大题。",
        "pitfall": "把「可串行化」和「无死锁」混为一谈会丢分。"
    },
    {
        "type": "short",
        "points": 8,
        "question": "ER 图转换为关系模式时，多对多联系如何处理？",
        "answer": "多对多联系应单独转换为一个关系，包含参与实体的主键作为外键；这些外键通常共同组成该联系关系的主键。若联系本身有属性，也放入这个联系关系中。",
        "explanation": "近年真题的数据模型题会要求列出表名、属性、主键、外键和参照表。",
        "pitfall": "不要把多对多的一方主键简单塞到另一方实体表中，那只能表达一对多。"
    },
    {
        "type": "short",
        "points": 8,
        "question": "Undo/Redo 恢复时如何确定 Redo 集合和 Undo 集合？",
        "answer": "已提交事务需要 Redo，崩溃时尚未提交的事务需要 Undo。若有非静止 checkpoint，要从最近完整 checkpoint 及其活跃事务集合开始向后扫描，同时考虑 checkpoint 时已活跃且之后是否提交。",
        "explanation": "Redo 用日志新值，Undo 用日志旧值。",
        "pitfall": "不要只看 <END CKPT> 之后出现的事务；checkpoint 中列出的活跃事务也要跟踪。"
    },
    {
        "type": "short",
        "points": 8,
        "question": "SQL 中 WHERE 和 HAVING 的区别是什么？",
        "answer": "WHERE 在分组前过滤原始行；HAVING 在 GROUP BY 之后过滤分组。聚集条件如 COUNT、SUM、AVG 通常写在 HAVING 中，普通行条件尽量写在 WHERE 中。",
        "explanation": "连接查询手算题要按 FROM/WHERE/GROUP BY/HAVING/SELECT 的顺序推中间结果。",
        "pitfall": "把 HAVING 当 WHERE 用，会导致分组前后语义混乱。"
    }
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(EPA_DIR, exist_ok=True)
    save_knowledge_html(
        BODY,
        os.path.join(EPA_DIR, "数据库系统期末复习知识清单.html"),
        "数据库系统期末复习知识清单",
    )
    save_test(
        QUESTIONS,
        os.path.join(EPA_DIR, "数据库系统期末自测题.html"),
        "数据库系统期末自测题",
        "基于课件-新版与近年真题提取结果生成，满分 60 分",
        duration_minutes=45,
    )


if __name__ == "__main__":
    main()
