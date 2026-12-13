import pytest
from lxml import html
from scrapy.http.request.form import _get_clickable


def _get_form(html_str):
    """Parse *html_str* and return the first <form> element.
    The returned element mimics the object used by Scrapy's FormRequest.
    """
    doc = html.fromstring(html_str)
    # lxml.html.HtmlElement has a .forms property (list of FormElement)
    # but when parsing a fragment without a surrounding <html>, .forms may be empty.
    # Use xpath to locate the form directly.
    form = doc.xpath('//form')[0]
    return form


def test_no_clickable_when_only_image_input():
    # Form contains only an input of type "image" – previously considered clickable,
    # but after the change it should not be.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <input type="image" name="img" src="/img.png" />
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    result = _get_clickable(None, form)
    assert result is None


def test_first_submit_input_is_clickable():
    # Form with a submit input; clickdata is None, so the first clickable is returned.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <input type="submit" name="btn" value="Go" />
        <input type="text" name="field" />
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    result = _get_clickable(None, form)
    assert result == ("btn", "Go")


def test_button_without_type_is_clickable():
    # A <button> without a type attribute should be considered clickable.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <button name="b">ClickMe</button>
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    result = _get_clickable(None, form)
    # No explicit value attribute, so value defaults to empty string.
    assert result == ("b", "")


def test_clickdata_nr_selects_correct_input():
    # Two inputs: first is text, second is submit. Using clickdata with 'nr':1 should
    # return the second input regardless of its type.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <input type="text" name="first" />
        <input type="submit" name="second" value="Send" />
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    clickdata = {"nr": 1}
    result = _get_clickable(clickdata, form)
    assert result == ("second", "Send")


def test_clickdata_xpath_match_single_element():
    # Provide clickdata that matches a single button by its name attribute.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <button type="submit" name="action" value="run">Run</button>
        <button name="other">Other</button>
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    clickdata = {"name": "action"}
    result = _get_clickable(clickdata, form)
    assert result == ("action", "run")


def test_clickdata_multiple_match_raises_value_error():
    # Two buttons share the same name; clickdata that only specifies the name should
    # trigger the "multiple elements" branch.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <button type="submit" name="dup" value="one">One</button>
        <button name="dup" value="two">Two</button>
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    clickdata = {"name": "dup"}
    with pytest.raises(ValueError) as excinfo:
        _get_clickable(clickdata, form)
    assert "Multiple elements found" in str(excinfo.value)


def test_clickdata_no_match_raises_value_error():
    # Clickdata does not correspond to any element in the form.
    html_str = """
    <html><body>
      <form action="/submit" method="post">
        <input type="submit" name="ok" value="OK" />
      </form>
    </body></html>
    """
    form = _get_form(html_str)
    clickdata = {"name": "nonexistent"}
    with pytest.raises(ValueError) as excinfo:
        _get_clickable(clickdata, form)
    assert "No clickable element matching" in str(excinfo.value)
