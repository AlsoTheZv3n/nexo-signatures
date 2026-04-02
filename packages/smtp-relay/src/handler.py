import logging
from email import message_from_bytes, policy

from aiosmtpd.smtp import Envelope, Session, SMTP

import httpx

from src.config import config
from src.forwarder import forward_mail
from src.injector import inject_signature
from src.loop_guard import mark_processed, should_skip
from src.tenant_router import extract_subdomain, get_tenant_config

logger = logging.getLogger("nexo.smtp.handler")


class NexoSmtpHandler:
    async def handle_EHLO(self, server: SMTP, session: Session, envelope: Envelope, hostname: str, responses: list[str]) -> list[str]:
        session.host_name = hostname  # type: ignore[attr-defined]
        return responses

    async def handle_DATA(self, server: SMTP, session: Session, envelope: Envelope) -> str:
        mail_from = envelope.mail_from or ""
        rcpt_tos = list(envelope.rcpt_tos)
        raw_data = envelope.content

        logger.info("Received mail from=%s to=%s (%d bytes)", mail_from, rcpt_tos, len(raw_data))

        # 1. Parse message
        message = message_from_bytes(raw_data, policy=policy.default)

        # 2. Anti-loop + skip checks
        if should_skip(message):
            logger.info("Message skipped by loop guard – forwarding without modification")
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        # 3. Determine tenant from EHLO hostname
        ehlo_hostname = getattr(session, "host_name", "") or ""
        subdomain = extract_subdomain(ehlo_hostname)
        if not subdomain:
            logger.warning("Could not extract subdomain from EHLO '%s' – forwarding unmodified", ehlo_hostname)
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        # 4. Fetch tenant config
        tenant_config = await get_tenant_config(subdomain)
        if not tenant_config:
            logger.warning("No tenant found for subdomain '%s' – forwarding unmodified", subdomain)
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        tenant_id = tenant_config.get("id")

        # 5. Fetch signature from backend
        signature_data = await self._fetch_signature(
            tenant_id=tenant_id,
            sender_email=mail_from,
            recipient_emails=rcpt_tos,
        )

        if not signature_data:
            logger.info("No signature matched for tenant=%s sender=%s – forwarding unmodified", tenant_id, mail_from)
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        signature_html = signature_data.get("html", "")
        signature_plain = signature_data.get("plain_text")

        if not signature_html:
            logger.info("Empty signature returned – forwarding unmodified")
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        # 6. Inject signature into MIME message
        try:
            modified_data = inject_signature(raw_data, signature_html, signature_plain)
        except Exception:
            logger.exception("Failed to inject signature – forwarding original message")
            await forward_mail(mail_from, rcpt_tos, raw_data)
            return "250 OK"

        # 7. Mark as processed (anti-loop)
        modified_message = message_from_bytes(modified_data, policy=policy.default)
        mark_processed(modified_message)
        final_data = modified_message.as_bytes()

        # 8. Forward processed mail
        success = await forward_mail(mail_from, rcpt_tos, final_data)
        if success:
            logger.info("Mail processed and forwarded (tenant=%s, signature=%s)", tenant_id, signature_data.get("signature_id"))
        else:
            logger.error("Failed to forward processed mail (tenant=%s)", tenant_id)

        return "250 OK"

    async def _fetch_signature(
        self,
        tenant_id: str,
        sender_email: str,
        recipient_emails: list[str],
    ) -> dict | None:
        """Fetch the appropriate signature from the backend."""
        url = f"{config.backend_url}/internal/signature"
        params = {
            "tenant_id": tenant_id,
            "sender_email": sender_email,
            "recipient_emails": ",".join(recipient_emails),
            "message_type": "new",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    return None
                else:
                    logger.error("Backend returned %d for signature fetch", response.status_code)
                    return None
        except httpx.HTTPError as e:
            logger.error("Failed to fetch signature: %s", e)
            return None
