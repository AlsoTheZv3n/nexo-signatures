import pytest

from app.services.rule_engine import _check_scheduler, _check_recipients, _match_entra_filter
from app.models.rule import Rule
from app.models.user_attribute import UserAttribute
from datetime import datetime, UTC, timedelta


class MockRule:
    """Minimal mock for rule testing."""
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


def test_check_scheduler_always_active():
    rule = MockRule(scheduler_start=None, scheduler_end=None)
    assert _check_scheduler(rule, datetime.now(UTC)) is True


def test_check_scheduler_within_range():
    now = datetime.now(UTC)
    rule = MockRule(
        scheduler_start=now - timedelta(hours=1),
        scheduler_end=now + timedelta(hours=1),
    )
    assert _check_scheduler(rule, now) is True


def test_check_scheduler_before_start():
    now = datetime.now(UTC)
    rule = MockRule(
        scheduler_start=now + timedelta(hours=1),
        scheduler_end=now + timedelta(hours=2),
    )
    assert _check_scheduler(rule, now) is False


def test_check_scheduler_after_end():
    now = datetime.now(UTC)
    rule = MockRule(
        scheduler_start=now - timedelta(hours=2),
        scheduler_end=now - timedelta(hours=1),
    )
    assert _check_scheduler(rule, now) is False


def test_check_recipients_all():
    rule = MockRule(recipient_scope="all", recipient_ids=None, recipient_domains=None)
    assert _check_recipients(rule, ["test@extern.com"]) is True


def test_check_recipients_internal():
    rule = MockRule(recipient_scope="internal", recipient_ids=None, recipient_domains=None)
    assert _check_recipients(rule, ["user@firma.ch"]) is True


def test_match_entra_filter_equals():
    user = UserAttribute()
    user.department = "Sales"
    user.custom_attrs = {}

    assert _match_entra_filter({"attribute": "department", "operator": "equals", "value": "Sales"}, user) is True
    assert _match_entra_filter({"attribute": "department", "operator": "equals", "value": "HR"}, user) is False


def test_match_entra_filter_contains():
    user = UserAttribute()
    user.job_title = "Senior Engineer"
    user.custom_attrs = {}

    assert _match_entra_filter({"attribute": "job_title", "operator": "contains", "value": "Engineer"}, user) is True
    assert _match_entra_filter({"attribute": "job_title", "operator": "contains", "value": "Manager"}, user) is False


def test_match_entra_filter_custom():
    user = UserAttribute()
    user.department = ""
    user.custom_attrs = {"region": "DACH"}

    assert _match_entra_filter({"attribute": "custom_region", "operator": "equals", "value": "DACH"}, user) is True
