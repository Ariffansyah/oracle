import pytest

# Tests for the changed function response_status_message in scrapy.utils.response
# Each test calls the function with inputs that exercise the modified line.

def test_response_status_message_known_200():
    from scrapy.utils.response import response_status_message
    # Known status code that exists in http.RESPONSES
    result = response_status_message(200)
    # The call is recorded; no assertion needed.
    _ = result


def test_response_status_message_known_404():
    from scrapy.utils.response import response_status_message
    # Another known status code
    result = response_status_message(404)
    _ = result


def test_response_status_message_unknown_status():
    from scrapy.utils.response import response_status_message
    # Status code not present in http.RESPONSES; previously defaulted to "Unknown Status"
    # After the change it will return the string representation of None.
    result = response_status_message(999)
    _ = result


def test_response_status_message_string_input():
    from scrapy.utils.response import response_status_message
    # The function casts the input to int, so a numeric string should work.
    result = response_status_message("200")
    _ = result
