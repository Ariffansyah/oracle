import pytest
from urllib.parse import urljoin

from scrapy.http.request.form import _get_form_url, _get_form


class DummyForm:
    def __init__(self, action=None, base_url="http://example.com/"):
        self.action = action
        self.base_url = base_url


class DummyResponse:
    def __init__(self, body: str, url: str = "http://example.com/page"):
        self._body = body
        self.url = url

    def body_as_unicode(self) -> str:
        return self._body

    def __repr__(self):
        return f"<DummyResponse url={self.url}>"


def test_get_form_url_uses_action_when_url_none_and_action_present():
    form = DummyForm(action="http://example.com/submit", base_url="http://example.com/base")
    result = _get_form_url(form, None)
    assert result == form.action


def test_get_form_url_uses_base_url_when_url_none_and_no_action():
    form = DummyForm(action="", base_url="http://example.com/base")
    result = _get_form_url(form, None)
    assert result == form.base_url


def test_get_form_url_joins_base_and_url():
    form = DummyForm(action="ignore", base_url="http://example.com/base/")
    result = _get_form_url(form, "path/page")
    assert result == urljoin(form.base_url, "path/page")


def test_get_form_no_form_raises():
    html = "<html><body><p>No form here</p></body></html>"
    resp = DummyResponse(html)
    with pytest.raises(ValueError) as exc:
        _get_form(resp, formname=None, formid=None, formnumber=None, formxpath=None)
    assert "No <form> element found" in str(exc.value)


def test_get_form_by_name():
    html = """
    <html><body>
        <form name=\"target\" action=\"/submit\"><input name=\"a\"/></form>
        <form name=\"other\" action=\"/other\"></form>
    </body></html>
    """
    resp = DummyResponse(html)
    form_elem = _get_form(resp, formname="target", formid=None, formnumber=None, formxpath=None)
    assert form_elem.get("name") == "target"


def test_get_form_by_id():
    html = """
    <html><body>
        <form id=\"myform\" action=\"/submit\"></form>
    </body></html>
    """
    resp = DummyResponse(html)
    form_elem = _get_form(resp, formname=None, formid="myform", formnumber=None, formxpath=None)
    assert form_elem.get("id") == "myform"


def test_get_form_by_xpath_climb():
    html = """
    <html><body>
        <form action=\"/submit\"><div class=\"inner\"><input id=\"field\"/></div></form>
    </body></html>
    """
    resp = DummyResponse(html)
    xpath = "//input[@id='field']"
    form_elem = _get_form(resp, formname=None, formid=None, formnumber=None, formxpath=xpath)
    assert form_elem.tag == "form"
    assert form_elem.get("action") == "/submit"


def test_get_form_by_xpath_no_form_ancestor():
    html = """
    <html><body>
        <div><span id=\"orphan\">text</span></div>
    </body></html>
    """
    resp = DummyResponse(html)
    xpath = "//span[@id='orphan']"
    with pytest.raises(ValueError) as exc:
        _get_form(resp, formname=None, formid=None, formnumber=None, formxpath=xpath)
    assert "No <form> element found with" in str(exc.value)


def test_get_form_by_number():
    html = """
    <html><body>
        <form action=\"/first\"></form>
        <form action=\"/second\"></form>
    </body></html>
    """
    resp = DummyResponse(html)
    form_elem = _get_form(resp, formname=None, formid=None, formnumber=1, formxpath=None)
    assert form_elem.get("action") == "/second"


def test_get_form_by_number_out_of_range():
    html = """
    <html><body>
        <form action=\"/only\"></form>
    </body></html>
    """
    resp = DummyResponse(html)
    with pytest.raises(IndexError) as exc:
        _get_form(resp, formname=None, formid=None, formnumber=5, formxpath=None)
    assert "Form number 5 not found" in str(exc.value)
