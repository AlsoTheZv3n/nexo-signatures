import logging
from email.message import EmailMessage

logger = logging.getLogger("nexo.smtp.loop_guard")

NEXO_PROCESSED_HEADER = "X-NexoProcessed"


def should_skip(message: EmailMessage) -> bool:
    """
    Returns True if this message should NOT be processed (skip injection).
    Reasons:
    - Already processed by NEXO (anti-loop)
    - Calendar invitation (text/calendar)
    - Non-Delivery Report (empty Return-Path)
    """
    # Anti-loop: already processed
    if message.get(NEXO_PROCESSED_HEADER, "").lower() == "true":
        logger.info("Skipping: already processed (X-NexoProcessed header present)")
        return True

    # NDR: empty Return-Path (only if header is explicitly present)
    return_path = message.get("Return-Path")
    if return_path is not None and (return_path == "<>" or return_path.strip() == ""):
        logger.info("Skipping: NDR detected (empty Return-Path)")
        return True

    # Calendar items
    content_type = message.get_content_type()
    if content_type == "text/calendar":
        logger.info("Skipping: calendar item (text/calendar)")
        return True

    # Check for calendar in multipart
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_type() == "text/calendar":
                logger.info("Skipping: calendar item found in multipart")
                return True

    return False


def mark_processed(message: EmailMessage) -> None:
    """Add the X-NexoProcessed header to prevent re-processing."""
    message[NEXO_PROCESSED_HEADER] = "true"
