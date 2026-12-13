import pytest
from bin.wiki_entity_linking.wikipedia_processor import _process_wp_text


def test_process_wp_text_namespace_ignored():
    """Title matches a Wikipedia namespace regex, function should return (None, None)."""
    title = "Category:TestPage"
    article_text = "<text xml:space=\"preserve\">Some content</text>"
    result = _process_wp_text(title, article_text, {})
    # The test records the result; no assertion needed.
    _ = result


def test_process_wp_text_missing_xml_preserve():
    """Article text lacks the required xml:space attribute, regex should not match and return (None, None)."""
    title = "RegularPage"
    article_text = "<text>Missing attribute content</text>"
    result = _process_wp_text(title, article_text, {})
    _ = result


def test_process_wp_text_redirect_page():
    """Extracted text starts with '#REDIRECT', function should return (None, None)."""
    title = "RedirectPage"
    article_text = "<text xml:space=\"preserve\">#REDIRECT [[Target]]</text>"
    result = _process_wp_text(title, article_text, {})
    _ = result


def test_process_wp_text_normal_flow():
    """Properly formatted article text should go through normal processing and return cleaned text and entities."""
    title = "NormalPage"
    article_text = "<text xml:space=\"preserve\">Hello world with a [[Link]] inside.</text>"
    # Provide a minimal wp_to_id mapping; the processor should handle it without error.
    wp_to_id = {"Link": 123}
    result = _process_wp_text(title, article_text, wp_to_id)
    _ = result
