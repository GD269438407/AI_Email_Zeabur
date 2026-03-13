# AI Export Hunter — 启动手册

## 🎯 项目功能
帮助外贸从业者通过 AI 自动找到海外买家并生成个性化开发邮件。

---

## 📁 项目结构

```
AI-Email-MVP/
├── ARCHITECTURE.md      ← 架构说明
├── README.md            ← 本文件
├── backend/
│   ├── main.py          ← FastAPI 后端
│   ├── buyer_search.py  ← 搜索买家
│   ├── company_scraper.py ← 抓取网站
│   ├── email_generator.py ← 生成开发信
│   ├── email_finder.py  ← 查找邮箱
│   ├── database.py      ← 数据库(SQLite/PostgreSQL)
│   ├── email_sender.py  ← 发送邮件
│   ├── integration.py   ← 全流程脚本
│   ├── config.py        ← 配置 & API Keys
│   ├── leads.db         ← 本地 SQLite 数据库（自动生成）
│   └── requirements.txt ← Python 依赖
└── frontend/
    ├── package.json
    ├── public/index.html
    └── src/
        ├── index.js
        └── App.jsx      ← React 主界面
```

---

## 🚀 启动步骤

### 第一步：启动后端

```bash
cd AI-Email-MVP/backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

后端启动后访问: http://localhost:8000

API 文档: http://localhost:8000/docs

---

### 第二步：启动前端

```bash
cd AI-Email-MVP/frontend
npm install
npm start
```

前端访问: http://localhost:3000

---

## 🔑 配置 API Keys（上线必须填写）

编辑 `backend/config.py`，或设置环境变量：

| 变量名 | 说明 | 获取地址 |
|--------|------|---------|
| `SERPAPI_KEY` | Google 搜索 API | https://serpapi.com |
| `OPENAI_API_KEY` | AI 生成邮件 | https://platform.openai.com |
| `SMTP_USER` | 发件邮箱 | 你的 Gmail / 企业邮箱 |
| `SMTP_PASSWORD` | 邮箱授权码 | 邮箱设置 → 应用密码 |

> ⚠️ **没有 API Key 时系统自动运行 Mock 模式**，可正常测试所有功能，填入 Key 后即可上线使用。

---

## 🤖 使用流程

### 方式一：全自动（推荐）

1. 填写「你的产品信息」（公司名、产品描述）
2. 输入产品关键词（如 `solar panel importer USA`）
3. 点击 **「🤖 全自动开发」**
4. 系统自动：搜索买家 → 抓取网站 → 生成邮件 → 保存线索
5. 切换到「线索管理」查看所有结果

### 方式二：手动逐步

1. 点击「🔍 搜索」找到买家列表
2. 对每个买家点击「✍️ 生成邮件」
3. 查看邮件内容，点击「💾 保存线索」
4. 在「线索管理」中复制邮件、更新跟进状态

---

## 📋 线索状态管理

| 状态 | 含义 |
|------|------|
| `new` | 新线索，未接触 |
| `contacted` | 已发送开发信 |
| `replied` | 客户已回复 |
| `closed` | 已成单/关闭 |

---

## 🛠️ 常见问题

**Q: 不懂代码，怎么部署？**
A: 只需要按照上面两个命令操作即可，不需要懂代码。

**Q: 没有 API Key 能用吗？**
A: 可以！Mock 模式下所有功能正常演示，不会调用外部服务。

**Q: 数据存在哪里？**
A: 本地 SQLite 数据库 `backend/leads.db`，无需安装额外数据库。

**Q: 怎么切换到真实模式？**
A: 在 `config.py` 中填入你的 SerpAPI Key 和 OpenAI Key 即可。
