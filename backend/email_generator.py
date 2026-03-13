"""
email_generator.py — 用 AI 生成个性化外贸开发信
"""
from openai import OpenAI
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, USE_MOCK
import json


MOCK_EMAIL = {
    "subject": "Quality Solar Panels — Trusted Chinese Manufacturer",
    "email_body": """Dear [Name],

I hope this message finds you well.

I noticed that Global Trading Co. is a leading importer of industrial equipment 
in North America, and I believe our products could be a great fit for your 
portfolio.

We are a Chinese manufacturer specializing in high-efficiency solar panels, 
with over 10 years of export experience. Our clients include distributors in 
the US, Europe, and Southeast Asia.

Here is why working with us makes sense:
• Competitive factory pricing — no middlemen
• ISO 9001 certified, CE & UL approved
• MOQ from 100 units, flexible payment terms
• 12-month product warranty

I would love to share our latest catalog and pricing with you. Would you be 
available for a quick 15-minute call this week?

Best regards,
[Your Name]
[Company Name]
[Phone / WhatsApp]
[Email]""",
}


def generate_cold_email(
    product_description: str,
    company_description: str,
    company_name: str = "",
    sender_name: str = "Sales Team",
    sender_company: str = "Our Company",
) -> dict:
    """
    生成个性化外贸开发信。

    Args:
        product_description: 你的产品描述
        company_description: 目标买家公司描述
        company_name: 目标公司名称
        sender_name: 发件人姓名
        sender_company: 发件人公司名

    Returns:
        dict: {"subject": "...", "email_body": "..."}
    """
    if USE_MOCK:
        print(f"[Mock模式] 生成邮件 → {company_name}")
        return MOCK_EMAIL

    # OPENAI_BASE_URL 为 None 时使用官方 OpenAI 地址；DeepSeek/Kimi 填对应地址
    client_kwargs = {"api_key": OPENAI_API_KEY}
    if OPENAI_BASE_URL:
        client_kwargs["base_url"] = OPENAI_BASE_URL
    client = OpenAI(**client_kwargs)

    prompt = f"""
You are an expert B2B sales copywriter specializing in international trade cold emails.

Write a professional, personalized cold email for an exporter trying to reach an overseas buyer.

Seller's product:
{product_description}

Target buyer company:
Name: {company_name}
Description: {company_description}

Requirements:
- Subject line: concise, compelling (max 10 words)
- Email body: 150-200 words, professional yet friendly
- Highlight product benefits relevant to the buyer
- Clear call to action (schedule a call or request catalog)
- Sign off as: {sender_name} from {sender_company}

Return JSON:
{{
  "subject": "...",
  "email_body": "..."
}}
"""

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"[EmailGenerator] AI 生成失败: {e}")
        return MOCK_EMAIL


if __name__ == "__main__":
    result = generate_cold_email(
        product_description="High-efficiency solar panels, 400W, CE certified, factory price",
        company_description="US-based wholesale buyer specializing in renewable energy products",
        company_name="SunPower Imports",
    )
    print(f"Subject: {result['subject']}")
    print(f"\n{result['email_body']}")
