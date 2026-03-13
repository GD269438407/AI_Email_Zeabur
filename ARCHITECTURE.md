# AI Export Hunter — 架构说明

## 目标
帮助外贸从业者通过 AI 自动找到海外买家并生成个性化开发邮件。

## 系统架构图

```
[用户浏览器 React前端]
        |
        ▼
[FastAPI 后端 main.py]
   /search_buyers  → buyer_search.py  → SerpAPI (Google搜索)
   /extract_company → company_scraper.py → 抓取网站 + AI摘要
   /generate_email  → email_generator.py → OpenAI GPT 生成邮件
   /find_email      → email_finder.py   → 解析联系页面
   /save_lead       → database.py       → PostgreSQL 存储
   /send_email      → email_sender.py   → SMTP 发送
        |
        ▼
[PostgreSQL 数据库]
```

## 项目目录结构

```
AI-Email-MVP/
├── ARCHITECTURE.md         ← 本文件
├── backend/
│   ├── main.py             ← FastAPI 主服务
│   ├── buyer_search.py     ← 搜索海外买家
│   ├── company_scraper.py  ← 抓取公司网站
│   ├── email_generator.py  ← AI 生成开发信
│   ├── email_finder.py     ← 查找公司邮箱
│   ├── database.py         ← 数据库操作
│   ├── email_sender.py     ← 发送邮件
│   ├── integration.py      ← 全流程整合
│   ├── config.py           ← 配置 & API Keys
│   └── requirements.txt    ← Python 依赖
└── frontend/
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── App.jsx
    │   ├── index.js
    │   └── components/
    │       ├── SearchPanel.jsx
    │       ├── CompanyList.jsx
    │       └── EmailModal.jsx
    ├── package.json
    └── README.md
```

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | React 18 + Axios |
| 后端 | Python 3.11 + FastAPI + Uvicorn |
| AI | OpenAI GPT-4o |
| 搜索 | SerpAPI (Google) |
| 数据库 | PostgreSQL + psycopg2 |
| 邮件 | SMTP (Gmail/企业邮箱) |

## Mock 模式
在未填入真实 API Key 时，系统自动使用 Mock 数据运行，方便本地测试。
