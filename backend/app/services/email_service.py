import logging
import smtplib
from email.message import EmailMessage

from app.core.config import Settings

log = logging.getLogger(__name__)


class EmailService:
    def __init__(self, settings: Settings) -> None:
        self._s = settings

    def send(self, to: str, subject: str, text: str, html: str | None = None) -> bool:
        msg = EmailMessage()
        msg["From"] = self._s.email_from
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(text)
        if html:
            msg.add_alternative(html, subtype="html")
        try:
            with smtplib.SMTP(self._s.smtp_host, self._s.smtp_port, timeout=10) as smtp:
                if self._s.smtp_use_tls:
                    smtp.starttls()
                if self._s.smtp_user:
                    smtp.login(self._s.smtp_user, self._s.smtp_password)
                smtp.send_message(msg)
            return True
        except (OSError, smtplib.SMTPException) as exc:
            log.error("Email to %s failed: %s", to, exc)
            return False
