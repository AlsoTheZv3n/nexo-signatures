import asyncio
import logging

import aiosmtplib

from src.config import config

logger = logging.getLogger("nexo.smtp.forwarder")

MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2  # seconds


async def forward_mail(
    envelope_from: str,
    envelope_to: list[str],
    message_data: bytes,
    smart_host: str | None = None,
    smart_host_port: int | None = None,
) -> bool:
    """
    Forward processed mail back to Exchange Online via the smart host.
    Implements retry with exponential backoff.
    """
    host = smart_host or config.exchange_smart_host
    port = smart_host_port or config.exchange_smart_host_port

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = await aiosmtplib.send(
                message_data,
                sender=envelope_from,
                recipients=envelope_to,
                hostname=host,
                port=port,
                start_tls=True,
                timeout=30,
            )
            logger.info(
                "Mail forwarded successfully to %s:%d (from=%s, to=%s, response=%s)",
                host, port, envelope_from, envelope_to, response,
            )
            return True

        except aiosmtplib.SMTPException as e:
            logger.error(
                "SMTP error forwarding mail (attempt %d/%d): %s",
                attempt, MAX_RETRIES, e,
            )
        except (OSError, asyncio.TimeoutError) as e:
            logger.error(
                "Connection error forwarding mail (attempt %d/%d): %s",
                attempt, MAX_RETRIES, e,
            )

        if attempt < MAX_RETRIES:
            wait = RETRY_BACKOFF_BASE ** attempt
            logger.info("Retrying in %d seconds...", wait)
            await asyncio.sleep(wait)

    logger.critical(
        "Failed to forward mail after %d attempts (from=%s, to=%s)",
        MAX_RETRIES, envelope_from, envelope_to,
    )
    return False
