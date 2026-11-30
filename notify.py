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
    """Text NOTIFY_SMS_TO via Twilio. Never raises (email is the primary channel).

    Needs secrets TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM (your
    Twilio number, E.164) and NOTIFY_SMS_TO (your phone, e.g. 9255551234).
    A no-op if any of them is missing. A trial account can only text numbers
    you've verified in the Twilio console, and prefixes a trial notice.
    """
    sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
    token = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
    sender = os.environ.get("TWILIO_FROM", "").strip()
    to = os.environ.get("NOTIFY_SMS_TO", "").strip()
    if not (sid and token and sender and to):
        return
    digits = "".join(c for c in to if c.isdigit())
    if not to.startswith("+"):
        digits = digits[-10:]
        to = "+1" + digits
    try:
        import requests
        url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
        r = requests.post(url, auth=(sid, token), timeout=20,
                          data={"From": sender, "To": to, "Body": message[:300]})
        print(f"twilio: {r.status_code} {r.text[:300]}")
        if r.status_code == 400 and '"code":572006' in r.text.replace(" ", ""):
            # Trial accounts may only send Twilio's predefined templates, so
            # fall back to a generic alert template (details are in the email).
            tpl = os.environ.get("TWILIO_TRIAL_TEMPLATE", "sms_account_alerts")
            r = requests.post(url, auth=(sid, token), timeout=20,
                              data={"From": sender, "To": to, "Body": tpl})
            print(f"twilio (trial template {tpl}): {r.status_code} {r.text[:300]}")
    except Exception as e:
        print(f"text send failed: {e}")
