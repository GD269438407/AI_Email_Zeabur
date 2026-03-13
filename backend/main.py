"""
main.py — FastAPI 后端服务
启动方式: uvicorn main:app --reload --port 8000
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import sys, os

# 确保可以导入同目录模块
sys.path.insert(0, os.path.dirname(__file__))

from buyer_search import search_buyers
from company_scraper import scrape_company
from email_generator import generate_cold_email
from email_finder import find_emails
from email_sender import send_email
from database import init_db, save_lead, get_all_leads, update_lead_status, delete_lead

# ── 初始化 ────────────────────────────────────────────────────
app = FastAPI(
    title="AI Export Hunter API",
    description="帮助外贸从业者找到海外买家并生成开发信",
    version="1.0.0",
)

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动时初始化数据库
@app.on_event("startup")
async def startup():
    init_db()
    print("✅ AI Export Hunter API 启动成功")


# ── 数据模型 ──────────────────────────────────────────────────

class SearchBuyersRequest(BaseModel):
    keyword: str
    num_results: Optional[int] = 10

class ExtractCompanyRequest(BaseModel):
    website_url: str

class GenerateEmailRequest(BaseModel):
    product_description: str
    company_description: str
    company_name: Optional[str] = ""
    sender_name: Optional[str] = "Sales Team"
    sender_company: Optional[str] = "Our Company"

class FindEmailRequest(BaseModel):
    website_url: str

class SaveLeadRequest(BaseModel):
    company_name: str
    website: str
    industry: Optional[str] = ""
    email: Optional[str] = ""
    email_subject: Optional[str] = ""
    email_body: Optional[str] = ""

class SendEmailRequest(BaseModel):
    to_email: str
    subject: str
    body: str

class UpdateStatusRequest(BaseModel):
    status: str


# ── API 路由 ──────────────────────────────────────────────────

@app.get("/api")
async def root():
    return {"message": "AI Export Hunter API is running 🚀", "version": "1.0.0"}


@app.post("/search_buyers")
async def api_search_buyers(req: SearchBuyersRequest):
    """根据关键词搜索海外买家"""
    try:
        buyers = search_buyers(req.keyword, req.num_results)
        return {"success": True, "count": len(buyers), "buyers": buyers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/extract_company")
async def api_extract_company(req: ExtractCompanyRequest):
    """抓取公司网站信息"""
    try:
        info = scrape_company(req.website_url)
        return {"success": True, "company_info": info}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate_email")
async def api_generate_email(req: GenerateEmailRequest):
    """AI 生成个性化开发信"""
    try:
        email = generate_cold_email(
            product_description=req.product_description,
            company_description=req.company_description,
            company_name=req.company_name,
            sender_name=req.sender_name,
            sender_company=req.sender_company,
        )
        return {"success": True, "email": email}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/find_email")
async def api_find_email(req: FindEmailRequest):
    """查找公司邮箱"""
    try:
        emails = find_emails(req.website_url)
        return {"success": True, "count": len(emails), "emails": emails}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/save_lead")
async def api_save_lead(req: SaveLeadRequest):
    """保存客户线索到数据库"""
    try:
        lead_id = save_lead(
            company_name=req.company_name,
            website=req.website,
            industry=req.industry,
            email=req.email,
            email_subject=req.email_subject,
            email_body=req.email_body,
        )
        return {"success": True, "lead_id": lead_id, "message": "线索已保存"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/leads")
async def api_get_leads():
    """获取所有客户线索"""
    try:
        leads = get_all_leads()
        return {"success": True, "count": len(leads), "leads": leads}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/leads/{lead_id}/status")
async def api_update_status(lead_id: int, req: UpdateStatusRequest):
    """更新线索状态"""
    try:
        update_lead_status(lead_id, req.status)
        return {"success": True, "message": f"线索 {lead_id} 状态已更新为 {req.status}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/leads/{lead_id}")
async def api_delete_lead(lead_id: int):
    """删除线索"""
    try:
        delete_lead(lead_id)
        return {"success": True, "message": f"线索 {lead_id} 已删除"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/send_email")
async def api_send_email(req: SendEmailRequest):
    """发送邮件"""
    try:
        result = send_email(req.to_email, req.subject, req.body)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── 启动入口（兼容 Railway / 本地）────────────────────────────
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))   # Railway 会自动注入 PORT 环境变量
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
