import os
import smtplib
from email.mime.text import MIMEText


def send_email(subject: str, body: str, to_addr: str | None = None) -> None:
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASS"]
    to_addr = to_addr or os.environ["NOTIFY_EMAIL_TO"]

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = to_addr

    with smtplib.SMTP(host, port, timeout=20) as server:
        server.starttls()
        server.login(user, password)
        server.sendmail(user, [to_addr], msg.as_string())



def send_text(message: str) -> None:
    """Text via your carrier's email-to-SMS gateway (e.g. 5551234567@vtext.com).

    No-op unless NOTIFY_SMS_TO is set. Never raises: the regular email is the
    primary channel, so a flaky gateway must not break the run.
    """
    to_addr = os.environ.get("NOTIFY_SMS_TO")
    if not to_addr:
        return
    try:
        send_email("", message[:150], to_addr=to_addr)
    except Exception as e:
        print(f"sms gateway send failed: {e}")
