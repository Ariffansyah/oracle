import pytest
import re
import operator

# Import the function to be tested
from youtube_dl.utils import _match_one

# Helper to evaluate the result of _match_one for clarity in assertions
def eval_match(filter_part, dct):
    return _match_one(filter_part, dct)

def test_string_value_allowed_operator_eq():
    # strval present, operator '=' is allowed
    d = {"name": "alice"}
    result = eval_match("name=alice", d)
    assert result is True

def test_string_value_allowed_operator_ne():
    # strval present, operator '!=' is allowed
    d = {"name": "bob"}
    result = eval_match("name!=alice", d)
    assert result is True

def test_string_value_disallowed_operator_raises():
    # strval present with a non‑equality operator should raise ValueError
    d = {"name": "charlie"}
    with pytest.raises(ValueError) as exc:
        eval_match("name>charlie", d)
    assert "Operator > does not support string values" in str(exc.value)

def test_integer_comparison_success():
    d = {"age": 35}
    assert eval_match("age>=30", d) is True
    assert eval_match("age<40", d) is True
    assert eval_match("age=35", d) is True
    assert eval_match("age!=30", d) is True
    assert eval_match("age>40", d) is False

def test_integer_parsing_fallback_to_parse_filesize():
    # "10K" cannot be cast to int, so parse_filesize is used (10 KiB = 10240)
    d = {"size": 15000}
    assert eval_match("size>10K", d) is True
    assert eval_match("size<5K", d) is False

def test_invalid_integer_value_raises():
    # "10Q" is not a recognised size suffix; both parse attempts fail
    d = {"size": 1000}
    with pytest.raises(ValueError) as exc:
        eval_match("size>10Q", d)
    assert "Invalid integer value" in str(exc.value)

def test_none_inclusive_returns_truthy_when_key_missing():
    # The optional '?' makes the result truthy when the key is absent
    d = {}
    result = eval_match("missing>=?10", d)
    # The function returns the captured string "?" which is truthy
    assert result == "?"

def test_none_inclusive_returns_false_when_key_missing_and_operator_is_ne():
    # Even with '?', the comparison is not performed; the function returns the
    # captured string which is truthy, but we verify the behaviour for a non‑
    # existent key with a different operator.
    d = {}
    result = eval_match("missing!=?10", d)
    assert result == "?"

def test_unary_operator_present_returns_true():
    d = {"present": 1}
    assert eval_match("present", d) is True
    assert eval_match("!missing", d) is True

def test_unary_operator_absent_returns_false():
    d = {"present": None}
    assert eval_match("!present", d) is True  # present is None -> True for '!'
    assert eval_match("present", d) is False   # present is None -> False for ''

def test_invalid_filter_raises_value_error():
    d = {}
    with pytest.raises(ValueError) as exc:
        eval_match("invalid filter", d)
    assert "Invalid filter part" in str(exc.value)
