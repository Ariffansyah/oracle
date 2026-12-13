import pytest
from urllib.parse import urljoin
import lxml.html

# Import the function under test
from scrapy.http.request.form import _get_form_url


def make_form(action, base_url):
    """Create a minimal lxml form element with given action and base_url.

    The returned element mimics the objects used by Scrapy's FormRequest.
    """
    # Create a simple HTML document containing a form with the specified action
    html = f"<html><body><form action=\"{action}\"></form></body></html>"
    root = lxml.html.fromstring(html)
    form = root.forms[0]
    # Scrapy sets ``base_url`` on the form element after parsing; we emulate that.
    form.base_url = base_url
    return form


def test_get_form_url_when_url_is_none_preserves_whitespace():
    # Action contains leading/trailing whitespace to verify that the new code does NOT strip it.
    action = " /submit "
    base = "http://example.com/path/"
    form = make_form(action, base)

    result = _get_form_url(form, None)
    # Expected result is urljoin(base, action) – urljoin keeps the whitespace as‑is.
    expected = urljoin(base, action)
    assert result == expected
    # Ensure the whitespace is indeed present in the resulting URL.
    assert result.endswith("/submit ")


def test_get_form_url_with_explicit_url_uses_given_url():
    action = "/ignored"
    base = "http://example.com/base/"
    form = make_form(action, base)

    # Provide an explicit URL; the function should ignore form.action.
    explicit_url = "other/page.html"
    result = _get_form_url(form, explicit_url)
    expected = urljoin(base, explicit_url)
    assert result == expected
