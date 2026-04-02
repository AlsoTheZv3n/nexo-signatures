import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from jinja2 import BaseLoader, Environment

logger = logging.getLogger("nexo.notifications")

_jinja_env = Environment(loader=BaseLoader(), autoescape=True)

NOTIFICATION_TEMPLATES = {
    "token_expiry_warning": {
        "subject": "NEXO Signatures – OAuth Token läuft bald ab",
        "html": """
        <div style="font-family:Inter,sans-serif;max-width:600px;margin:0 auto;background:#0f172a;color:#f8fafc;padding:40px;">
            <div style="border-left:3px solid #60a5fa;padding-left:20px;margin-bottom:30px;">
                <h1 style="font-family:'Space Grotesk',sans-serif;font-size:24px;margin:0;">Token Expiry Warning</h1>
                <p style="color:#94a3b8;margin-top:8px;">Tenant: {{ tenant_name }}</p>
            </div>
            <p style="color:#94a3b8;line-height:1.6;">
                Der OAuth Token für den Tenant <strong style="color:#f8fafc;">{{ tenant_name }}</strong> läuft in
                <strong style="color:#60a5fa;">{{ days_remaining }} Tagen</strong> ab.
            </p>
            <p style="color:#94a3b8;line-height:1.6;">
                Bitte erneuern Sie den Token um den Entra ID Sync aufrechtzuerhalten.
            </p>
            <a href="{{ refresh_url }}" style="display:inline-block;margin-top:20px;padding:12px 24px;background:#60a5fa;color:#020617;text-decoration:none;font-family:'Space Grotesk',sans-serif;font-size:12px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;">
                Token erneuern
            </a>
        </div>
        """,
    },
    "connector_error": {
        "subject": "NEXO Signatures – Connector Problem erkannt",
        "html": """
        <div style="font-family:Inter,sans-serif;max-width:600px;margin:0 auto;background:#0f172a;color:#f8fafc;padding:40px;">
            <div style="border-left:3px solid #f87171;padding-left:20px;margin-bottom:30px;">
                <h1 style="font-family:'Space Grotesk',sans-serif;font-size:24px;margin:0;">Connector Alert</h1>
                <p style="color:#94a3b8;margin-top:8px;">Tenant: {{ tenant_name }}</p>
            </div>
            <p style="color:#94a3b8;line-height:1.6;">{{ error_message }}</p>
        </div>
        """,
    },
    "sync_error": {
        "subject": "NEXO Signatures – Entra Sync Fehler",
        "html": """
        <div style="font-family:Inter,sans-serif;max-width:600px;margin:0 auto;background:#0f172a;color:#f8fafc;padding:40px;">
            <div style="border-left:3px solid #fbbf24;padding-left:20px;margin-bottom:30px;">
                <h1 style="font-family:'Space Grotesk',sans-serif;font-size:24px;margin:0;">Sync Error</h1>
                <p style="color:#94a3b8;margin-top:8px;">Tenant: {{ tenant_name }}</p>
            </div>
            <p style="color:#94a3b8;line-height:1.6;">{{ error_details }}</p>
        </div>
        """,
    },
    "license_warning": {
        "subject": "NEXO Signatures – Lizenz-Warnung",
        "html": """
        <div style="font-family:Inter,sans-serif;max-width:600px;margin:0 auto;background:#0f172a;color:#f8fafc;padding:40px;">
            <div style="border-left:3px solid #fbbf24;padding-left:20px;margin-bottom:30px;">
                <h1 style="font-family:'Space Grotesk',sans-serif;font-size:24px;margin:0;">License Warning</h1>
                <p style="color:#94a3b8;margin-top:8px;">Tenant: {{ tenant_name }}</p>
            </div>
            <p style="color:#94a3b8;line-height:1.6;">
                {{ usage_percent }}% der Lizenzen sind verwendet ({{ used }}/{{ limit }}).
            </p>
            <a href="mailto:sales@nexo.ch" style="display:inline-block;margin-top:20px;padding:12px 24px;background:#60a5fa;color:#020617;text-decoration:none;font-family:'Space Grotesk',sans-serif;font-size:12px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;">
                Upgrade anfragen
            </a>
        </div>
        """,
    },
}


def render_notification(template_name: str, context: dict) -> tuple[str, str]:
    """Render a notification email. Returns (subject, html_body)."""
    template = NOTIFICATION_TEMPLATES.get(template_name)
    if not template:
        raise ValueError(f"Unknown notification template: {template_name}")

    subject = template["subject"]
    html_template = _jinja_env.from_string(template["html"])
    html_body = html_template.render(**context)

    return subject, html_body


async def send_notification(
    to_email: str,
    template_name: str,
    context: dict,
    smtp_host: str = "localhost",
    smtp_port: int = 587,
    smtp_user: str | None = None,
    smtp_password: str | None = None,
    from_email: str = "noreply@nexo.ch",
) -> bool:
    """Send a notification email."""
    subject, html_body = render_notification(template_name, context)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"NEXO Signatures <{from_email}>"
    msg["To"] = to_email

    msg.attach(MIMEText(html_body, "html"))

    try:
        if smtp_user and smtp_password:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.send_message(msg)

        logger.info("Notification sent: %s -> %s", template_name, to_email)
        return True
    except Exception:
        logger.exception("Failed to send notification %s to %s", template_name, to_email)
        return False
