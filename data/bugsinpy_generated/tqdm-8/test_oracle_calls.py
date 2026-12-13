import pytest
from tqdm._tqdm import tqdm


def test_format_meter_custom_bar_format():
    """Exercise the code path that formats left/right parts of a custom bar.
    The commit changed the line that formats ``l_bar`` and ``r_bar`` when a
    ``{bar}`` placeholder is present in ``bar_format``.
    """
    result = tqdm.format_meter(
        n=5,
        total=10,
        elapsed=2.0,
        ncols=30,
        prefix='Pref',
        ascii=False,
        unit='it',
        unit_scale=False,
        rate=None,
        bar_format='{l_bar}{bar}{r_bar}'
    )
    # No assertions – the test runner records the return value.
    assert isinstance(result, str)


def test_format_meter_without_bar_placeholder():
    """Call ``format_meter`` with a ``bar_format`` that does **not** contain
    ``{bar}``. This exercises the alternative branch and ensures the function
    still works when the custom format omits the progress bar placeholder.
    """
    result = tqdm.format_meter(
        n=3,
        total=0,
        elapsed=1.0,
        ncols=0,
        prefix='',
        ascii=True,
        unit='it',
        unit_scale=False,
        rate=2.0,
        bar_format='Progress: {n}/{total}'
    )
    assert isinstance(result, str)
