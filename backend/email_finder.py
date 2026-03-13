"""
email_finder.py — 查找公司邮箱（解析网站 + 猜测模式）
"""
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from config import USE_MOCK


MOCK_EMAILS = [
    {"email": "info@globaltrading.com", "source": "mock", "confidence": "medium"},
]

# 常见联系页路径
CONTACT_PATHS = [
    "/contact", "/contact-us", "/about", "/about-us",
    "/team", "/company", "/reach-us", "/get-in-touch",
]

# 常见邮箱前缀猜测
EMAIL_PREFIXES = ["info", "sales", "contact", "hello", "trade", "export", "sourcing"]

EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)


def _extract_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.replace("www.", "")


def _scrape_emails_from_page(url: str) -> list[str]:
    """抓取指定页面上的邮箱"""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; EmailBot/1.0)"}
    try:
        resp = requests.get(url, headers=headers, timeout=8)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(" ")
        return list(set(EMAIL_REGEX.findall(text)))
    except Exception:
        return []


def find_emails(website_url: str) -> list[dict]:
    """
    尝试查找公司邮箱。

    策略：
    1. 抓取主页
    2. 抓取常见联系页面
    3. 猜测常见邮箱格式

    Args:
        website_url: 公司网站 URL

    Returns:
        list of dict: [{"email", "source", "confidence"}, ...]
    """
    if USE_MOCK:
        print(f"[Mock模式] 查找邮箱: {website_url}")
        return MOCK_EMAILS

    domain = _extract_domain(website_url)
    found_emails = []
    seen = set()

    def add_email(email: str, source: str, confidence: str):
        if email not in seen and "@" in email:
            # 过滤明显无效的（图片/文件扩展名误匹配）
            if not any(email.endswith(ext) for ext in [".png", ".jpg", ".gif", ".css"]):
                seen.add(email)
                found_emails.append({"email": email, "source": source, "confidence": confidence})

    # Step 1: 抓取主页
    for email in _scrape_emails_from_page(website_url):
        add_email(email, "homepage", "high")

    # Step 2: 抓取联系页面
    for path in CONTACT_PATHS:
        contact_url = urljoin(website_url, path)
        for email in _scrape_emails_from_page(contact_url):
            add_email(email, f"contact_page:{path}", "high")
        if found_emails:
            break  # 找到就停止

    # Step 3: 猜测常见邮箱格式
    if not found_emails:
        for prefix in EMAIL_PREFIXES:
            guessed = f"{prefix}@{domain}"
            add_email(guessed, "guessed_pattern", "low")

    return found_emails if found_emails else [
        {"email": f"info@{domain}", "source": "fallback_guess", "confidence": "low"}
    ]


if __name__ == "__main__":
    emails = find_emails("https://www.example.com")
    for e in emails:
        print(f"📧 {e['email']} ({e['source']}, 置信度: {e['confidence']})")
