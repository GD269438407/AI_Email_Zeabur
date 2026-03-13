"""
配置文件 — 填入你的真实 API Key 后即可上线

支持的 AI 模型（通过环境变量 AI_PROVIDER 切换，默认 deepseek）：
  - deepseek   → DeepSeek Chat（推荐，免费额度大，价格极低）
  - kimi        → Kimi / 月之暗面
  - openai      → OpenAI GPT-4o（需付费）
"""
import os

# ── SerpAPI (Google 搜索) ──────────────────────────────────────
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")          # 填入 SerpAPI Key

# ── AI 模型选择 ────────────────────────────────────────────────
# 通过环境变量 AI_PROVIDER 选择模型：deepseek / kimi / openai
# Railway 部署时在「Variables」里填入此变量
AI_PROVIDER = os.getenv("AI_PROVIDER", "deepseek").lower()

_AI_CONFIGS = {
    "deepseek": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "base_url":    "https://api.deepseek.com",
        "model":       "deepseek-chat",
    },
    "kimi": {
        "api_key_env": "KIMI_API_KEY",
        "base_url":    "https://api.moonshot.cn/v1",
        "model":       "moonshot-v1-8k",
    },
    "openai": {
        "api_key_env": "OPENAI_API_KEY",
        "base_url":    None,                         # 使用 OpenAI 官方地址
        "model":       "gpt-4o",
    },
}

_cfg = _AI_CONFIGS.get(AI_PROVIDER, _AI_CONFIGS["deepseek"])

OPENAI_API_KEY  = os.getenv(_cfg["api_key_env"], "")
OPENAI_BASE_URL = _cfg["base_url"]
OPENAI_MODEL    = os.getenv("AI_MODEL", _cfg["model"])

# ── PostgreSQL ────────────────────────────────────────────────
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/ai_export_hunter"
)

# ── SMTP 邮件发送 ─────────────────────────────────────────────
SMTP_HOST     = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT     = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER     = os.getenv("SMTP_USER", "")          # 你的发件邮箱
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")      # 邮箱密码/授权码

# ── Mock 模式 ──────────────────────────────────────────────────
# 没有填 API Key 时自动使用 Mock 数据，方便本地测试
USE_MOCK = not SERPAPI_KEY or not OPENAI_API_KEY
