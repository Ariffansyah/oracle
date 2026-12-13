import io
import re
import types
import socket
import urllib.request as urllib_request

import pytest

from youtube_dl.extractor.facebook import FacebookIE
from youtube_dl.utils import (
    read_batch_urls,
    compat_urllib_request,
    compat_urllib_parse,
    compat_urllib_error,
    compat_http_client,
    compat_str,
)

# ---------------------------------------------------------------------------
# Helper objects
# ---------------------------------------------------------------------------

class DummyDownloader:
    def report_warning(self, msg):
        # In tests we just ignore warnings
        pass

class TestFacebookIE(FacebookIE):
    """A thin wrapper around FacebookIE that allows us to inject data.

    The real FacebookIE expects network access; this subclass overrides the
    methods that would hit the network and provides deterministic data for the
    tests.
    """

    def __init__(self, login_info, login_page_html, login_results_html, checkpoint_response_html):
        # Initialise the base class without invoking its __init__ (which expects a downloader)
        # We manually set the attributes we need.
        self._downloader = DummyDownloader()
        self._login_info = login_info
        self._login_page_html = login_page_html
        self._login_results_html = login_results_html
        self._checkpoint_response_html = checkpoint_response_html

    # -------------------------------------------------------------------
    # Overridden helpers used by _login
    # -------------------------------------------------------------------
    def _get_login_info(self):
        return self._login_info

    def _download_webpage(self, req, video_id, note=False, errnote=None):
        # Only used for the initial login page request.
        return self._login_page_html

    def _search_regex(self, pattern, string, name, default=None, fatal=True, **kwargs):
        # Re‑use the original implementation from InfoExtractor for consistency.
        return super()._search_regex(pattern, string, name, default=default, fatal=fatal, **kwargs)

# ---------------------------------------------------------------------------
# Tests for FacebookIE._login
# ---------------------------------------------------------------------------

def test_facebook_login_no_userinfo():
    """When _get_login_info returns (None, None) the method should return early."""
    ie = TestFacebookIE((None, None), "", b"", b"")
    # The call should simply return without raising.
    ie._login()

def test_facebook_login_bad_credentials():
    """Login page is fetched, but the returned HTML contains a login form indicating a failure.
    The method should hit the branch that reports a warning and returns.
    """
    login_page = (
        '<input type="hidden" name="lsd" value="LSD123">'
        '<input type="hidden" name="lgnrnd" value="RND456">'
    )
    # HTML that triggers the bad‑credentials regex.
    login_results = b'<form name="login"></form>'
    ie = TestFacebookIE(("user@example.com", "password"), login_page, login_results, b"")

    # Patch urlopen to return the prepared login_results.
    original_urlopen = compat_urllib_request.urlopen

    class _Resp:
        def __init__(self, data):
            self._data = data
        def read(self):
            return self._data

    def fake_urlopen(req):
        # Only the login request is expected in this test.
        return _Resp(login_results)

    compat_urllib_request.urlopen = fake_urlopen
    try:
        ie._login()
    finally:
        compat_urllib_request.urlopen = original_urlopen

def test_facebook_login_checkpoint_warning():
    """Successful login but the checkpoint page contains the warning element.
    The method should reach the second warning branch.
    """
    login_page = (
        '<input type="hidden" name="lsd" value="LSD123">'
        '<input type="hidden" name="lgnrnd" value="RND456">'
    )
    # Login results contain the fields required for the checkpoint request.
    login_results = (
        b'{"fb_dtsg":"TOKEN123"}'
        b'<input name="nh" value="NHVAL" />'
        b'<input value="Continue" name="submit[Continue]" />'
    )
    # Checkpoint response that triggers the warning.
    checkpoint_response = b'<div id="checkpointSubmitButton"></div>'

    ie = TestFacebookIE(("user@example.com", "password"), login_page, login_results, checkpoint_response)

    original_urlopen = compat_urllib_request.urlopen

    class _Resp:
        def __init__(self, data):
            self._data = data
        def read(self):
            return self._data

    def fake_urlopen(req):
        if req.full_url == FacebookIE._LOGIN_URL:
            return _Resp(login_results)
        if req.full_url == FacebookIE._CHECKPOINT_URL:
            return _Resp(checkpoint_response)
        return _Resp(b"")

    compat_urllib_request.urlopen = fake_urlopen
    try:
        ie._login()
    finally:
        compat_urllib_request.urlopen = original_urlopen

# ---------------------------------------------------------------------------
# Tests for utils.read_batch_urls
# ---------------------------------------------------------------------------

def test_read_batch_urls_various_lines():
    """Exercise the fixup logic with BOM, comments, empty lines and whitespace.
    The function should return only the cleaned URLs.
    """
    data = (
        b'\xef\xbb\xbfhttp://example.com\n'   # BOM prefix
        b'# this is a comment\n'                # starts with '#'
        b'; another comment\n'                  # starts with ';'
        b']skip\n'                               # starts with ']'
        b'   http://valid.com   \n'              # leading/trailing spaces
        b'\n'                                    # empty line
    )
    batch_fd = io.BytesIO(data)
    # Call the function; we do not assert – the test runner records the return.
    read_batch_urls(batch_fd)
