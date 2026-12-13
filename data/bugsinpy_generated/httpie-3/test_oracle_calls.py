import pytest
from httpie.sessions import Session, SESSION_IGNORED_HEADER_PREFIXES

def make_session():
    s = Session()
    # Ensure a fresh headers dict for each test
    if 'headers' not in s:
        s['headers'] = {}
    else:
        s['headers'].clear()
    return s

def test_update_headers_none_value():
    """Pass a header whose value is ``None``.
    The old code skipped this case, the new code attempts ``decode`` and
    raises an ``AttributeError``. The exception (or lack thereof) is what the
    test harness records.
    """
    session = make_session()
    request_headers = {"X-None": None}
    # This call may raise; the test runner will capture the exception.
    session.update_headers(request_headers)

def test_update_headers_user_agent():
    """A ``User-Agent`` header that starts with ``HTTPie/`` must be ignored.
    The header should not appear in ``session['headers']`` after the call.
    """
    session = make_session()
    request_headers = {"User-Agent": b"HTTPie/2.4"}
    session.update_headers(request_headers)
    assert "User-Agent" not in session["headers"]

def test_update_headers_ignored_prefix():
    """Headers whose name matches an ignored prefix must not be stored.
    The test uses the first prefix defined in ``SESSION_IGNORED_HEADER_PREFIXES``.
    """
    session = make_session()
    if not SESSION_IGNORED_HEADER_PREFIXES:
        pytest.skip("No ignored header prefixes defined in the module")
    prefix = SESSION_IGNORED_HEADER_PREFIXES[0]
    header_name = f"{prefix}Test"
    request_headers = {header_name: b"value"}
    session.update_headers(request_headers)
    assert header_name not in session["headers"]

def test_update_headers_normal():
    """A regular header should be decoded and stored.
    The value is a ``bytes`` object that should become a UTF‑8 string.
    """
    session = make_session()
    request_headers = {"Accept": b"application/json"}
    session.update_headers(request_headers)
    assert session["headers"].get("Accept") == "application/json"
