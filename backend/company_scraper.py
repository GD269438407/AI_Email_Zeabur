"""
company_scraper.py — 抓取公司网站，提取公司信息并用 AI 摘要
"""
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK


MOCK_COMPANY_INFO = {
    "company_description": "A leading importer and distributor of industrial equipment, "
                           "serving clients across North America and Europe since 2001.",
    "industry": "Industrial Equipment Import & Distribution",
    "keywords": ["industrial equipment", "importer", "wholesale", "B2B", "North America"],
}


def _fetch_page_text(url: str, timeout: int = 10) -> str:
    """抓取网页并提取可见文字"""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[Scraper] 无法访问 {url}: {e}")
        return ""

    soup = BeautifulSoup(resp.text, "html.parser")

    # 移除无用标签
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)
    # 截取前 3000 字，避免 Token 超限
    return text[:3000]


def _summarize_with_ai(text: str, website: str) -> dict:
    """用 OpenAI 提取公司信息"""
    client = OpenAI(api_key=OPENAI_API_KEY)

    prompt = f"""
You are a business analyst. Based on the following website content, extract:
1. A 2-3 sentence company description
2. Industry category (e.g. "Electronics Importer", "Food Distributor")
3. 3-5 relevant keywords

Website: {website}
Content:
{text}

Return JSON format:
{{
  "company_description": "...",
  "industry": "...",
  "keywords": ["...", "...", "..."]
}}
"""
    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        import json
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"[AI摘要] 失败: {e}")
        return MOCK_COMPANY_INFO


def scrape_company(website_url: str) -> dict:
    """
    抓取公司网站并返回结构化信息。

    Args:
        website_url: 公司网站 URL

    Returns:
        dict: {"company_description", "industry", "keywords"}
    """
    if USE_MOCK:
        print(f"[Mock模式] 抓取网站: {website_url}")
        return {**MOCK_COMPANY_INFO, "website": website_url}

    print(f"[Scraper] 正在抓取: {website_url}")
    text = _fetch_page_text(website_url)

    if not text:
        return {**MOCK_COMPANY_INFO, "website": website_url}

    result = _summarize_with_ai(text, website_url)
    result["website"] = website_url
    return result


if __name__ == "__main__":
    info = scrape_company("https://www.example.com")
    print(info)
