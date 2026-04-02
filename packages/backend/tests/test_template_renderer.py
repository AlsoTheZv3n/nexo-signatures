import pytest

from app.services.template_renderer import _render_template, _html_to_plain, _build_template_context
from app.models.user_attribute import UserAttribute


def test_render_basic_placeholders():
    template = "<p>{{firstName}} {{lastName}} - {{jobTitle}}</p>"
    context = {"firstName": "Max", "lastName": "Muster", "jobTitle": "CEO"}
    result = _render_template(template, context)
    assert "Max Muster - CEO" in result


def test_render_conditional_block():
    template = "{% if phone %}Tel: {{phone}}{% endif %}"
    assert "Tel: +41" in _render_template(template, {"phone": "+41 44 123 4567"})
    assert _render_template(template, {"phone": ""}) == ""


def test_render_missing_placeholder():
    template = "<p>{{firstName}} {{nonexistent}}</p>"
    # Should not crash, just leave empty
    result = _render_template(template, {"firstName": "Max"})
    assert "Max" in result


def test_html_to_plain():
    html = "<p>Hello <strong>World</strong></p><br/><p>Second line</p>"
    plain = _html_to_plain(html)
    assert "Hello World" in plain
    assert "Second line" in plain


def test_build_template_context():
    user = UserAttribute()
    user.given_name = "Anna"
    user.surname = "Müller"
    user.display_name = "Anna Müller"
    user.job_title = "CTO"
    user.department = "Engineering"
    user.email = "anna@firma.ch"
    user.phone = "+41 44 111 2222"
    user.mobile = "+41 79 333 4444"
    user.company = "Muster AG"
    user.city = "Zürich"
    user.country = "Schweiz"
    user.photo_url = "https://cdn.nexo.ch/photos/anna.jpg"
    user.custom_attrs = {"linkedinUrl": "https://linkedin.com/in/anna"}

    ctx = _build_template_context(user)

    assert ctx["firstName"] == "Anna"
    assert ctx["lastName"] == "Müller"
    assert ctx["email"] == "anna@firma.ch"
    assert ctx["custom_linkedinUrl"] == "https://linkedin.com/in/anna"
