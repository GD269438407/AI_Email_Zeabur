"""
buyer_search.py — 根据产品关键词搜索海外潜在买家
"""
import requests
from config import SERPAPI_KEY, USE_MOCK


# ── Mock 数据（无 API Key 时使用）────────────────────────────────
MOCK_BUYERS = [
    {
        "company_name": "Global Trading Co.",
        "website": "https://www.globaltrading.com",
        "title": "Global Trading Co. — Import & Export Solutions",
        "snippet": "Leading importer of industrial equipment from China."
    },
    {
        "company_name": "Pacific Imports Ltd.",
        "website": "https://www.pacificimports.com",
        "title": "Pacific Imports Ltd. — Your Sourcing Partner",
        "snippet": "We source quality products from Asian manufacturers."
    },
    {
        "company_name": "Euro Supply Chain GmbH",
        "website": "https://www.eurosupplychain.de",
        "title": "Euro Supply Chain — Wholesale & Distribution",
        "snippet": "European distributor specializing in electronics and machinery."
    },
    {
        "company_name": "Sunrise Wholesale Inc.",
        "website": "https://www.sunrisewholesale.us",
        "title": "Sunrise Wholesale — US Importer",
        "snippet": "US-based wholesale buyer for consumer goods."
    },
    {
        "company_name": "TradeBridge Partners",
        "website": "https://www.tradebridge.co.uk",
        "title": "TradeBridge — UK Import Specialists",
        "snippet": "Connecting UK buyers with Asian suppliers since 2005."
    },
]


def search_buyers(product_keyword: str, num_results: int = 10) -> list[dict]:
    """
    根据产品关键词搜索海外买家。

    Args:
        product_keyword: 产品关键词，如 "solar panels importer"
        num_results: 返回结果数量

    Returns:
        list of dict: [{"company_name", "website", "title", "snippet"}, ...]
    """
    if USE_MOCK:
        print(f"[Mock模式] 搜索买家: {product_keyword}")
        return MOCK_BUYERS[:num_results]

    # ── 真实 SerpAPI 搜索 ─────────────────────────────────────
    query = f"{product_keyword} importer wholesale buyer"
    params = {
        "q": query,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "num": num_results,
        "hl": "en",
        "gl": "us",
    }

    try:
        response = requests.get(
            "https://serpapi.com/search",
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        print(f"[SerpAPI] 请求失败: {e}")
        return MOCK_BUYERS[:num_results]

    results = []
    for item in data.get("organic_results", []):
        # 提取域名作为公司名
        website = item.get("link", "")
        domain = website.replace("https://", "").replace("http://", "").split("/")[0]
        company_name = domain.replace("www.", "").replace(".com", "").replace(".co", "").title()

        results.append({
            "company_name": company_name,
            "website": website,
            "title": item.get("title", ""),
            "snippet": item.get("snippet", ""),
        })

    return results


if __name__ == "__main__":
    # 测试运行
    buyers = search_buyers("solar panel importer", num_results=5)
    for b in buyers:
        print(f"✓ {b['company_name']} — {b['website']}")
