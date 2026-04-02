from email.message import EmailMessage

from src.loop_guard import should_skip, mark_processed, NEXO_PROCESSED_HEADER


def _make_message(**headers) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = headers.get("from", "sender@test.ch")
    msg["To"] = headers.get("to", "recipient@test.ch")
    msg["Subject"] = headers.get("subject", "Test")
    if "return_path" in headers:
        msg["Return-Path"] = headers["return_path"]
    if "content_type" in headers:
        msg.set_type(headers["content_type"])
    if "x_nexo" in headers:
        msg[NEXO_PROCESSED_HEADER] = headers["x_nexo"]
    msg.set_content(headers.get("body", "Test body"))
    return msg


def test_normal_message_not_skipped():
    msg = _make_message()
    assert should_skip(msg) is False


def test_already_processed_skipped():
    msg = _make_message(x_nexo="true")
    assert should_skip(msg) is True


def test_ndr_skipped():
    msg = _make_message(return_path="<>")
    assert should_skip(msg) is True


def test_mark_processed():
    msg = _make_message()
    assert should_skip(msg) is False
    mark_processed(msg)
    assert msg[NEXO_PROCESSED_HEADER] == "true"
