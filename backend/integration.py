"""
integration.py — 全流程自动化脚本
工作流: 输入产品关键词 → 搜索买家 → 抓取网站 → 生成邮件 → 保存线索
"""
import json
from buyer_search import search_buyers
from company_scraper import scrape_company
from email_generator import generate_cold_email
from email_finder import find_emails
from database import init_db, save_lead


def run_full_pipeline(
    product_keyword: str,
    product_description: str,
    sender_name: str = "Sales Team",
    sender_company: str = "Our Company",
    max_buyers: int = 5,
) -> list[dict]:
    """
    完整的 AI 外贸开发流程。

    Args:
        product_keyword: 产品关键词（用于搜索）
        product_description: 产品详细描述（用于生成邮件）
        sender_name: 发件人姓名
        sender_company: 发件人公司
        max_buyers: 最多处理多少个买家

    Returns:
        list of dict: 所有已保存的线索
    """
    print("=" * 60)
    print("🚀 AI Export Hunter — 全流程开始")
    print(f"   关键词: {product_keyword}")
    print(f"   最多处理: {max_buyers} 个买家")
    print("=" * 60)

    # Step 0: 初始化数据库
    init_db()

    # Step 1: 搜索买家
    print("\n📡 Step 1: 搜索海外买家...")
    buyers = search_buyers(product_keyword, num_results=max_buyers)
    print(f"   找到 {len(buyers)} 个买家")

    results = []

    for i, buyer in enumerate(buyers, 1):
        print(f"\n── 处理第 {i}/{len(buyers)} 个买家: {buyer['company_name']} ──")

        try:
            # Step 2: 抓取公司信息
            print(f"   🔍 Step 2: 抓取网站 {buyer['website']}")
            company_info = scrape_company(buyer["website"])
            company_description = company_info.get("company_description", buyer.get("snippet", ""))
            industry = company_info.get("industry", "")

            # Step 3: 查找邮箱
            print(f"   📧 Step 3: 查找邮箱...")
            emails = find_emails(buyer["website"])
            primary_email = emails[0]["email"] if emails else ""

            # Step 4: 生成开发信
            print(f"   ✍️  Step 4: 生成开发信...")
            email_content = generate_cold_email(
                product_description=product_description,
                company_description=company_description,
                company_name=buyer["company_name"],
                sender_name=sender_name,
                sender_company=sender_company,
            )

            # Step 5: 保存线索
            print(f"   💾 Step 5: 保存线索...")
            lead_id = save_lead(
                company_name=buyer["company_name"],
                website=buyer["website"],
                industry=industry,
                email=primary_email,
                email_subject=email_content.get("subject", ""),
                email_body=email_content.get("email_body", ""),
                status="new",
            )

            lead = {
                "lead_id": lead_id,
                "company_name": buyer["company_name"],
                "website": buyer["website"],
                "industry": industry,
                "email": primary_email,
                "email_subject": email_content.get("subject", ""),
                "email_body": email_content.get("email_body", ""),
                "status": "new",
            }
            results.append(lead)
            print(f"   ✅ 完成! Lead ID={lead_id}, 邮箱={primary_email}")

        except Exception as e:
            print(f"   ❌ 处理 {buyer['company_name']} 失败: {e}")
            continue

    print("\n" + "=" * 60)
    print(f"✅ 全流程完成! 共处理 {len(results)}/{len(buyers)} 个买家")
    print("=" * 60)

    return results


if __name__ == "__main__":
    leads = run_full_pipeline(
        product_keyword="solar panel importer USA",
        product_description=(
            "High-efficiency monocrystalline solar panels, 400W-600W, "
            "CE and UL certified, competitive factory price, "
            "10+ years manufacturing experience, MOQ 50 units"
        ),
        sender_name="Michael Zhang",
        sender_company="SunPower Manufacturing Co.",
        max_buyers=3,
    )

    print("\n📋 生成的线索列表:")
    for lead in leads:
        print(f"\n  [{lead['lead_id']}] {lead['company_name']}")
        print(f"      网站: {lead['website']}")
        print(f"      邮箱: {lead['email']}")
        print(f"      主题: {lead['email_subject']}")
