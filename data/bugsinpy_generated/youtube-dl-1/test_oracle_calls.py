import pytest
from youtube_dl.utils import _match_one

def test_unary_operator_without_exclamation_false_value():
    """Call _match_one with a unary operator (empty) and a boolean False value.

    The filter part ``"key"`` matches the unary operator branch.  Before the
    commit the lambda returned ``(v is True)`` for booleans, so the result was
    ``False``.  After the commit the lambda returns ``v is not None`` which is
    ``True`` for ``False``.  The test does not assert the exact value – the
    recording infrastructure will capture the difference – but it ensures the
    code path is exercised and that the call completes without raising.
    """
    result = _match_one('key', {'key': False})
    # Ensure the function returned a boolean; the actual value may differ
    # between the pre‑ and post‑commit versions.
    assert isinstance(result, bool)

def test_unary_operator_with_exclamation_false_value():
    """Call _match_one with the ``!`` unary operator and a boolean False value.

    The filter part ``"!key"`` also hits the unary‑operator branch.  Prior to
    the change the lambda evaluated ``(v is False)`` for booleans, yielding
    ``True``.  After the change it evaluates ``v is None``, yielding ``False``.
    As with the previous test we only verify that the call succeeds and
    returns a boolean; the difference will be recorded by the test harness.
    """
    result = _match_one('!key', {'key': False})
    assert isinstance(result, bool)
