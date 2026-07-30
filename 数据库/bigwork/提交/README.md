# Clash Royale 卡牌管理系统

数据库系统课程工程作业。基于 Flask + PyMySQL + MySQL 实现的小型卡牌信息管理系统。

---

## 目录结构

```
提交/
├── 数据库工程作业.doc / .pdf   # 实验报告
├── clash-royale.sql            # 建表语句（按顺序执行）
├── database-operations.sql     # 触发器、存储过程、视图
├── test-data.sql               # 测试数据
├── app.py                      # Flask 主程序入口
├── db.py                       # 数据库连接与操作封装
├── config.py                   # 数据库连接配置
├── requirements.txt            # Python 依赖列表
├── templates/                  # HTML 页面模板
├── static/                     # CSS 样式文件
└── image/                      # 系统运行截图
```

---

## 运行步骤

### 第一步：准备数据库

在 MySQL 中依次执行以下三个文件：

```sql
-- 建表
source clash-royale.sql

-- 创建触发器、存储过程、视图
source database-operations.sql

-- 插入测试数据
source test-data.sql
```

### 第二步：修改数据库配置

编辑 `config.py`，填入实际的 MySQL 连接信息：

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your password",      # 改为你的密码
    "database": "clash_royale",
    "charset": "utf8mb4",
}
```

### 第三步：安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 第四步：启动程序

```bash
python app.py
```

启动后在浏览器访问 `http://127.0.0.1:5000`

---

## AI 使用说明

本项目在以下方面借助 AI 工具辅助完成：

- **前端开发**：HTML 模板与 CSS 样式的编写
- **调试**：错误排查与修复建议
- **润色与完善**：代码逻辑优化、文档表述改进
  
---

## 功能说明

| 页面 | 路由 | 对应数据库操作 |
|------|------|----------------|
| 首页 | `/` | 数据库连接状态检测 |
| 卡牌收藏查询 | `/collection` | 视图查询（`v_player_card_collection`） |
| 添加卡牌 | `/ownership/add` | 触发器控制插入（检查等级合法性） |
| 卡牌升级 | `/upgrade` | 存储过程更新（`sp_upgrade_card`） |
| 删除玩家 | `/player/delete` | 事务删除（`sp_delete_player`） |
| 聚合统计 | `/statistics` | 多表连接聚合查询 |
