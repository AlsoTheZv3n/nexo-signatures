from src.injector import inject_signature_html, inject_signature_plain


def test_inject_html_new_message():
    html = "<html><body><p>Hello</p></body></html>"
    sig = '<div class="sig">-- Signature --</div>'
    result = inject_signature_html(html, sig)
    assert "-- Signature --" in result
    assert result.index("-- Signature --") < result.index("</body>")


def test_inject_html_reply_with_outlook_separator():
    html = '<html><body><p>My reply</p><div id="divRplyFwdMsg">Original message</div></body></html>'
    sig = '<div class="sig">-- Sig --</div>'
    result = inject_signature_html(html, sig)
    # Signature should appear before the reply separator
    assert result.index("-- Sig --") < result.index("divRplyFwdMsg")


def test_inject_html_reply_with_gmail_quote():
    html = '<html><body><p>Reply text</p><blockquote>Quoted content</blockquote></body></html>'
    sig = "<p>-- MySig --</p>"
    result = inject_signature_html(html, sig)
    assert result.index("-- MySig --") < result.index("blockquote")


def test_inject_html_no_body_tag():
    html = "<p>Simple content</p>"
    sig = "<p>-- Sig --</p>"
    result = inject_signature_html(html, sig)
    assert "-- Sig --" in result


def test_inject_plain_new_message():
    plain = "Hello World"
    sig = "\n-- \nMax Muster\nCEO"
    result = inject_signature_plain(plain, sig)
    assert "Max Muster" in result


def test_inject_plain_with_original_message():
    plain = "My reply\n\n-----Original Message-----\nFrom: Someone"
    sig = "\n--\nMax"
    result = inject_signature_plain(plain, sig)
    assert result.index("Max") < result.index("-----Original Message-----")
