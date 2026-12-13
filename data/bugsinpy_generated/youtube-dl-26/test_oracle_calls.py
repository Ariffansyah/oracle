import re
import sys

# Import the function to be tested from the project
from youtube_dl.utils import js_to_json


def test_hex_number_without_word_boundary():
    """Hex number preceded by a letter should be converted after the commit.
    Before the change the leading "a" prevented the match because of the
    word‑boundary (\b). After the change the number is matched and replaced
    with its decimal representation.
    """
    code = "a0x10"
    result = js_to_json(code)
    # The test runner records the printed value and any exception.
    print(result)


def test_octal_number_without_word_boundary():
    """Octal number preceded by a letter should be converted after the commit.
    Similar to the hex case, the leading "b" does not create a word boundary.
    """
    code = "b012"
    result = js_to_json(code)
    print(result)


def test_hex_number_with_colon_without_word_boundary():
    """Hex number followed by a colon should be converted to a quoted key.
    The colon handling is exercised together with the removed word boundary.
    """
    code = "c0x10:"
    result = js_to_json(code)
    print(result)


def test_hex_number_with_word_boundary():
    """Hex number at the start of the string (word boundary present).
    This case should behave the same before and after the commit.
    """
    code = "0x1F"
    result = js_to_json(code)
    print(result)


def test_octal_number_with_word_boundary():
    """Octal number at the start of the string (word boundary present).
    This case should also be unchanged by the commit.
    """
    code = "0755"
    result = js_to_json(code)
    print(result)


def test_non_number_identifier():
    """An identifier that looks like a number but is not a standalone token.
    The function should leave it untouched.
    """
    code = "varName0xFF"
    result = js_to_json(code)
    print(result)
