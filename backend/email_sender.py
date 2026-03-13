"""
email_sender.py — SMTP 邮件发送模块
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, USE_MOCK


def send_email(to_email: str, subject: str, body: str) -> dict:
    """
    发送邮件。

    Args:
        to_email: 收件人邮箱
        subject: 邮件主题
        body: 邮件正文（纯文本）

    Returns:
        dict: {"success": True/False, "message": "..."}
    """
    if USE_MOCK or not SMTP_USER:
        print(f"[Mock模式] 模拟发送邮件:")
        print(f"  To: {to_email}")
        print(f"  Subject: {subject}")
        print(f"  Body preview: {body[:100]}...")
        return {
            "success": True,
            "message": f"[Mock] 邮件已模拟发送至 {to_email}",
            "mock": True,
        }

    # ── 构建邮件 ──────────────────────────────────────────────
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to_email

    # 纯文本版本
    text_part = MIMEText(body, "plain", "utf-8")
    msg.attach(text_part)

    # HTML 版本（自动将换行转为 <br>）
    html_body = body.replace("\n", "<br>")
    html_part = MIMEText(
        f"<html><body style='font-family:Arial,sans-serif;line-height:1.6'>{html_body}</body></html>",
        "html",
        "utf-8",
    )
    msg.attach(html_part)

    # ── 发送 ───────────────────────────────────────────────────
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, to_email, msg.as_string())

        print(f"[EmailSender] ✅ 已发送至 {to_email}")
        return {"success": True, "message": f"邮件已成功发送至 {to_email}"}

    except smtplib.SMTPAuthenticationError:
        msg_err = "SMTP 认证失败，请检查邮箱账号和密码/授权码"
        print(f"[EmailSender] ❌ {msg_err}")
        return {"success": False, "message": msg_err}

    except smtplib.SMTPException as e:
        msg_err = f"SMTP 错误: {e}"
        print(f"[EmailSender] ❌ {msg_err}")
        return {"success": False, "message": msg_err}

    except Exception as e:
        msg_err = f"发送失败: {e}"
        print(f"[EmailSender] ❌ {msg_err}")
        return {"success": False, "message": msg_err}


if __name__ == "__main__":
    result = send_email(
        to_email="test@example.com",
        subject="Test Cold Email",
        body="Hello, this is a test email from AI Export Hunter.",
    )
    print(result)
