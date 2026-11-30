import os
import smtplib
from email.mime.text import MIMEText


def send_email(subject: str, body: str) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASS"]
    to_addr = os.environ["NOTIFY_EMAIL_TO"]

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr

    with smtplib.SMTP(host, port, timeout=20) as server:
        server.starttls()
        server.login(user, password)
        server.sendmail(user, [to_addr], msg.as_string())


def send_text(message: str) -> None:
    """Best-effort SMS via Textbelt. No-op unless TEXTBELT_PHONE is set.

    Uses TEXTBELT_KEY (defaults to the free "textbelt" key, 1 text/day).
    Never raises: the email is the primary channel.
    """
    phone = os.environ.get("TEXTBELT_PHONE")
    if not phone:
        return
    try:
        import requests
        r = requests.post(
            "https://textbelt.com/text",
            data={"phone": phone, "message": message[:300],
                  "key": os.environ.get("TEXTBELT_KEY") or "textbelt"},
            timeout=20,
        )
        print(f"textbelt: {r.status_code} {r.text[:200]}")
    except Exception as e:
        print(f"textbelt failed: {e}")
