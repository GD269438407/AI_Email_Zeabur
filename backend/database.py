"""
database.py — 数据库操作（PostgreSQL）& SQLite 本地 fallback
"""
import sqlite3
import json
import os
from datetime import datetime
from config import DATABASE_URL

# 判断是否使用 PostgreSQL（有 psycopg2）还是 SQLite（本地测试）
try:
    import psycopg2
    import psycopg2.extras
    USE_POSTGRES = True
except ImportError:
    USE_POSTGRES = False

# SQLite 本地数据库路径（用于测试）
SQLITE_PATH = os.path.join(os.path.dirname(__file__), "leads.db")


# ── SQLite 实现 ────────────────────────────────────────────────

def _get_sqlite_conn():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库表（首次运行时调用）"""
    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id              SERIAL PRIMARY KEY,
                company_name    TEXT,
                website         TEXT,
                industry        TEXT,
                email           TEXT,
                email_subject   TEXT,
                email_body      TEXT,
                status          TEXT DEFAULT 'new',
                created_at      TIMESTAMP DEFAULT NOW(),
                updated_at      TIMESTAMP DEFAULT NOW()
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
    else:
        conn = _get_sqlite_conn()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name    TEXT,
                website         TEXT,
                industry        TEXT,
                email           TEXT,
                email_subject   TEXT,
                email_body      TEXT,
                status          TEXT DEFAULT 'new',
                created_at      TEXT DEFAULT (datetime('now')),
                updated_at      TEXT DEFAULT (datetime('now'))
            );
        """)
        conn.commit()
        conn.close()
    print("[DB] 数据库初始化完成")


def save_lead(
    company_name: str,
    website: str,
    industry: str = "",
    email: str = "",
    email_subject: str = "",
    email_body: str = "",
    status: str = "new",
) -> int:
    """
    保存一条客户线索。

    Returns:
        int: 新记录 ID
    """
    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO leads (company_name, website, industry, email, email_subject, email_body, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (company_name, website, industry, email, email_subject, email_body, status))
        row_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return row_id
    else:
        conn = _get_sqlite_conn()
        cur = conn.execute("""
            INSERT INTO leads (company_name, website, industry, email, email_subject, email_body, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (company_name, website, industry, email, email_subject, email_body, status))
        conn.commit()
        row_id = cur.lastrowid
        conn.close()
        return row_id


def get_all_leads() -> list[dict]:
    """查询所有线索"""
    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM leads ORDER BY created_at DESC;")
        rows = [dict(r) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return rows
    else:
        conn = _get_sqlite_conn()
        rows = conn.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]


def update_lead_status(lead_id: int, status: str) -> bool:
    """更新线索状态（new / contacted / replied / closed）"""
    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute(
            "UPDATE leads SET status=%s, updated_at=NOW() WHERE id=%s;",
            (status, lead_id)
        )
        conn.commit()
        cur.close()
        conn.close()
    else:
        conn = _get_sqlite_conn()
        conn.execute(
            "UPDATE leads SET status=?, updated_at=datetime('now') WHERE id=?",
            (status, lead_id)
        )
        conn.commit()
        conn.close()
    return True


def delete_lead(lead_id: int) -> bool:
    """删除线索"""
    if USE_POSTGRES:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute("DELETE FROM leads WHERE id=%s;", (lead_id,))
        conn.commit()
        cur.close()
        conn.close()
    else:
        conn = _get_sqlite_conn()
        conn.execute("DELETE FROM leads WHERE id=?", (lead_id,))
        conn.commit()
        conn.close()
    return True


if __name__ == "__main__":
    init_db()
    lead_id = save_lead(
        company_name="Test Company",
        website="https://test.com",
        industry="Electronics",
        email="info@test.com",
        email_subject="Partnership Opportunity",
        email_body="Hello, we would like to...",
    )
    print(f"[DB] 已保存线索 ID={lead_id}")

    all_leads = get_all_leads()
    print(f"[DB] 共 {len(all_leads)} 条线索")
    for lead in all_leads:
        print(f"  - [{lead['id']}] {lead['company_name']} | {lead['status']}")
