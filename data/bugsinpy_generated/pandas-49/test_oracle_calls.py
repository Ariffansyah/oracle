import pytest

def test_str_repeat_with_na():
    """Call str_repeat with pandas NA value to hit the removed early‑return path.
    The current implementation should attempt the multiplication and raise a
    TypeError, whereas the previous version would have returned the NA unchanged.
    """
    from pandas.core.strings import str_repeat
    from pandas._libs import missing as libmissing

    # The function expects an array‑like of values and a repeat count.
    # Using a list with a single NA element exercises the removed conditional.
    arr = [libmissing.NA]
    repeats = 3
    # The call is expected to raise TypeError in the post‑commit code.
    with pytest.raises(TypeError):
        str_repeat(arr, repeats)


def test_str_repeat_with_bytes():
    """Call str_repeat with a normal bytes object to ensure the regular path works.
    This exercises the try/except block that remains after the NA check was removed.
    """
    from pandas.core.strings import str_repeat

    arr = [b'abc']
    repeats = 2
    result = str_repeat(arr, repeats)
    # The function returns a list (or array‑like) of repeated values.
    assert result == [b'abcabc']
