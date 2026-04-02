from src.tenant_router import extract_subdomain


def test_extract_subdomain_full():
    assert extract_subdomain("abc123.smtp.nexo.ch") == "abc123"


def test_extract_subdomain_short():
    assert extract_subdomain("test.smtp.nexo.ch") == "test"


def test_extract_subdomain_with_extra_parts():
    assert extract_subdomain("sub.extra.smtp.nexo.ch") == "sub"


def test_extract_subdomain_bare():
    assert extract_subdomain("smtp.nexo.ch") == "smtp"


def test_extract_subdomain_empty():
    assert extract_subdomain("") is None


def test_extract_subdomain_single():
    assert extract_subdomain("localhost") is None
