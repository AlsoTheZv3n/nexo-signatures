import logging
import re
from email import policy
from email.message import EmailMessage

logger = logging.getLogger("nexo.smtp.injector")

# Pattern to find the boundary between the latest reply and quoted content
# Matches common reply separators used by Outlook, Gmail, etc.
REPLY_SEPARATOR_PATTERNS = [
    r'<div\s+id=["\']?divRplyFwdMsg["\']?',  # Outlook Web
    r'<div\s+style=["\']border-top',  # Outlook desktop reply border
    r'<blockquote',  # Gmail-style quote
    r'<div\s+class=["\']gmail_quote["\']',  # Gmail
    r'-----\s*Original\s*Message\s*-----',  # Plain text Outlook
    r'On\s+.+wrote:',  # Gmail plain text
    r'Am\s+.+schrieb\s+',  # German Outlook/Gmail
]

REPLY_SEPARATOR_RE = re.compile("|".join(REPLY_SEPARATOR_PATTERNS), re.IGNORECASE)


def inject_signature_html(html_body: str, signature_html: str) -> str:
    """
    Inject HTML signature into the email body.
    Positions the signature directly below the latest reply text,
    before any quoted/forwarded content (CodeTwo-style).
    """
    # Try to find a reply separator
    match = REPLY_SEPARATOR_RE.search(html_body)
    if match:
        # Insert signature before the reply separator
        insert_pos = match.start()
        return html_body[:insert_pos] + signature_html + html_body[insert_pos:]

    # No reply separator found - this is a new message
    # Insert before closing </body> tag if present
    body_close = html_body.lower().rfind("</body>")
    if body_close != -1:
        return html_body[:body_close] + signature_html + html_body[body_close:]

    # Fallback: append at the end
    return html_body + signature_html


def inject_signature_plain(plain_body: str, signature_plain: str) -> str:
    """
    Inject plain text signature into the email body.
    """
    # Look for reply markers in plain text
    plain_separators = [
        "-----Original Message-----",
        "-------- Originalnachricht --------",
    ]
    for sep in plain_separators:
        idx = plain_body.find(sep)
        if idx != -1:
            return plain_body[:idx] + "\n" + signature_plain + "\n\n" + plain_body[idx:]

    # Check for "On ... wrote:" pattern
    on_wrote = re.search(r"\nOn .+ wrote:\n", plain_body)
    if on_wrote:
        return plain_body[:on_wrote.start()] + "\n" + signature_plain + "\n" + plain_body[on_wrote.start():]

    # New message: append at end
    return plain_body + "\n\n" + signature_plain


def inject_signature(raw_message: bytes, signature_html: str, signature_plain: str | None = None) -> bytes:
    """
    Parse a raw MIME email, inject HTML (and optionally plain text) signature,
    and return the modified raw email bytes.
    """
    msg = EmailMessage()
    msg = msg.__class__()  # Reset
    from email import message_from_bytes
    parsed = message_from_bytes(raw_message, policy=policy.default)

    if not parsed.is_multipart():
        content_type = parsed.get_content_type()
        if content_type == "text/html":
            body = parsed.get_content()
            new_body = inject_signature_html(body, signature_html)
            parsed.set_content(new_body, subtype="html")
        elif content_type == "text/plain" and signature_plain:
            body = parsed.get_content()
            new_body = inject_signature_plain(body, signature_plain)
            parsed.set_content(new_body)
        return parsed.as_bytes()

    # Multipart message: walk through parts and inject into html and plain
    html_injected = False
    plain_injected = False

    for part in parsed.walk():
        content_type = part.get_content_type()

        if content_type == "text/html" and not html_injected:
            body = part.get_content()
            new_body = inject_signature_html(body, signature_html)
            part.set_content(new_body, subtype="html")
            html_injected = True
            logger.debug("Injected HTML signature")

        elif content_type == "text/plain" and not plain_injected and signature_plain:
            body = part.get_content()
            new_body = inject_signature_plain(body, signature_plain)
            part.set_content(new_body)
            plain_injected = True
            logger.debug("Injected plain text signature")

    if not html_injected:
        logger.warning("No text/html part found in multipart message – signature not injected")

    return parsed.as_bytes()
