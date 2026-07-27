"""User notification helpers."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

from career_os.core.config import get_settings
from career_os.core.logging import get_logger

log = get_logger(__name__)


def notify(root: Path, subject: str, body: str) -> Path:
    """Append a local notification; email if SMTP configured."""
    path = root / "generated" / "reports" / "notifications.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(f"SUBJECT: {subject}\n{body}\n---\n")
    settings = get_settings()
    if settings.smtp_host and settings.smtp_username and settings.notify_email_to:
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = settings.smtp_username
            msg["To"] = settings.notify_email_to
            msg.set_content(body)
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
                smtp.starttls()
                if settings.smtp_password:
                    smtp.login(settings.smtp_username, settings.smtp_password)
                smtp.send_message(msg)
            log.info("Email notification sent to %s", settings.notify_email_to)
        except Exception as exc:  # noqa: BLE001
            log.warning("Email notification failed: %s", exc)
    else:
        log.info("Notification written to %s", path)
    return path
