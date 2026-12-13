import warnings
from scrapy.selector.unified import Selector
from scrapy.http import TextResponse

def test_selector_init_both_response_and_text():
    response = TextResponse(url='http://example.com', body=b'response body', encoding='utf-8')
    # Both `response` and `text` are supplied. Before the commit this raises ValueError;
    # after the commit the constructor should succeed and use `text` to build a new response.
    selector = Selector(response=response, text='override text')
    _ = selector.response

def test_selector_init_response_only():
    response = TextResponse(url='http://example.com', body=b'response body', encoding='utf-8')
    selector = Selector(response=response)
    _ = selector.response

def test_selector_init_text_only():
    selector = Selector(text='just some text')
    _ = selector.text

def test_selector_init_root_and_deprecated_root():
    # Only the deprecated `_root` argument is provided – a warning is emitted.
    selector = Selector(_root='//div')
    _ = selector.root
    # Both `root` and `_root` are provided – `_root` should be ignored.
    selector2 = Selector(root='//span', _root='//div')
    _ = selector2.root
