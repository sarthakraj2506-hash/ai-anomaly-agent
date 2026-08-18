from __future__ import annotations

import os
import smtplib
from dataclasses import dataclass
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv

from .detect import Anomaly
from .summarize import build_business_summary


@dataclass
class AlertResult:
    emailed: bool
    saved_path: Path
    subject: str
    body: str
    detail: str


def build_alert_email(
    anomalies: list[Anomaly],
    summary: str,
    *,
    business_name: str = "ShopFlow D2C",
) -> tuple[str, str]:
    date = anomalies[0].latest_date if anomalies else datetime.now().strftime("%Y-%m-%d")
    subject = f"[Anomaly Alert] {business_name} — {len(anomalies)} concerning metric(s) on {date}"
    if not anomalies:
        subject = f"[Anomaly Check] {business_name} — all clear on {date}"

    lines = [
        f"Hi team,",
        "",
        summary,
        "",
        "Flagged metrics:",
    ]
    if not anomalies:
        lines.append("- None")
    else:
        for a in anomalies:
            lines.append(
                f"- {a.metric}: {a.direction} {a.pct_change_vs_baseline:+.1f}% vs 14-day baseline "
                f"(z={a.z_score:+.2f}, severity={a.severity})"
            )
    lines.extend(
        [
            "",
            "Please review campaigns, funnel conversion, and refund reasons today.",
            "",
            "- AI Anomaly Agent",
            "(Automated watcher for Excel business metrics)",
        ]
    )
    return subject, "\n".join(lines)


def save_alert(
    subject: str,
    body: str,
    out_path: str | Path,
) -> Path:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(f"Subject: {subject}\n\n{body}\n", encoding="utf-8")
    return out_path


def send_email_if_configured(subject: str, body: str) -> tuple[bool, str]:
    load_dotenv()
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    mail_from = os.getenv("ALERT_FROM") or user
    mail_to = os.getenv("ALERT_TO")
    port = int(os.getenv("SMTP_PORT") or "587")

    if not all([host, user, password, mail_from, mail_to]):
        return False, "SMTP not configured — skipped live send (sample alert file was still saved)."

    msg = MIMEMultipart()
    msg["From"] = mail_from
    msg["To"] = mail_to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP(host, port, timeout=30) as server:
        server.starttls()
        server.login(user, password)
        server.send_message(msg)
    return True, f"Email sent to {mail_to}"


def create_alert(
    anomalies: list[Anomaly],
    *,
    out_path: str | Path,
    business_name: str = "ShopFlow D2C",
    send: bool = True,
) -> AlertResult:
    summary = build_business_summary(anomalies, business_name=business_name)
    subject, body = build_alert_email(anomalies, summary, business_name=business_name)
    saved = save_alert(subject, body, out_path)
    emailed = False
    detail = "Live email disabled."
    if send and anomalies:
        emailed, detail = send_email_if_configured(subject, body)
    elif not anomalies:
        detail = "No concerning anomalies — email not required."
    return AlertResult(
        emailed=emailed,
        saved_path=saved,
        subject=subject,
        body=body,
        detail=detail,
    )
