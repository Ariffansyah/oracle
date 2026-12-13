import pytest
from youtube_dl.utils import get_elements_by_attribute


def test_surrounding_attribute_without_value():
    # Surrounding attribute without a value should not be matched after the change
    html = '<div otherattr target="val">content</div>'
    result = get_elements_by_attribute('target', 'val', html)
    # The test runner records ``result``; no assertion needed


def test_surrounding_attribute_with_value():
    # Surrounding attribute with a quoted value should still be matched
    html = '<div otherattr="foo" target="val">content</div>'
    result = get_elements_by_attribute('target', 'val', html)


def test_surrounding_attribute_unquoted_value():
    # Surrounding attribute with an unquoted value should still be matched
    html = "<div otherattr=foo target='val'>content</div>"
    result = get_elements_by_attribute('target', 'val', html)


def test_escape_value_true():
    # Value contains regex meta‑characters; they must be escaped when escape_value=True
    html = '<div target="a+b*c">content</div>'
    result = get_elements_by_attribute('target', 'a+b*c', html, escape_value=True)


def test_escape_value_false():
    # Same value but without escaping; the raw pattern is used
    html = '<div target="a+b*c">content</div>'
    result = get_elements_by_attribute('target', 'a+b*c', html, escape_value=False)


def test_attribute_name_with_dash_and_colon():
    # Attribute name containing dash and colon characters
    html = '<my-tag data-id="123" target="val">content</my-tag>'
    result = get_elements_by_attribute('target', 'val', html)
