import pytest

# Tests for tqdm.format_meter (static method) and tqdm.utils.disp_trim
# These calls exercise the code paths introduced/modified in the recent commit.

# tqdm.format_meter is a static method of the tqdm class defined in tqdm/std.py.
# It internally uses many helper classes (Bar, FormatReplace, etc.) which are
# imported when the tqdm package is imported, so we can call it directly.

def test_format_meter_total_with_ncols():
    """Call format_meter with a known total and a truthy ncols.
    This triggers the branch that ends with ``if ncols: return disp_trim(...)``.
    """
    from tqdm import tqdm
    # Basic parameters: n < total, elapsed time > 0, ncols > 0.
    result = tqdm.format_meter(
        n=5,
        total=10,
        elapsed=2.0,
        ncols=20,          # truthy, forces disp_trim call
        prefix='test',
        ascii=False,
        unit='it',
        unit_scale=False,
        rate=None,
        bar_format=None,
        postfix=None,
        unit_divisor=1000,
    )
    # The result is recorded by the test harness; we do not assert here.
    _ = result


def test_format_meter_no_total_barformat_with_ncols():
    """Call format_meter with no total but a custom bar_format and ncols.
    This exercises the ``elif bar_format:`` branch which also ends with the
    ``if ncols: return disp_trim(...)`` change.
    """
    from tqdm import tqdm
    result = tqdm.format_meter(
        n=5,
        total=None,        # no total
        elapsed=2.0,
        ncols=30,          # truthy, forces disp_trim call
        prefix='demo',
        ascii=False,
        unit='it',
        unit_scale=False,
        rate=None,
        bar_format='|{bar}|',  # custom format
        postfix=None,
        unit_divisor=1000,
    )
    _ = result


def test_format_meter_without_ncols():
    """Call format_meter with ncols set to ``None`` (falsy).
    The function should return the formatted string directly without invoking
    ``disp_trim``.
    """
    from tqdm import tqdm
    result = tqdm.format_meter(
        n=3,
        total=7,
        elapsed=1.5,
        ncols=None,        # falsy, no disp_trim
        prefix='no_ncols',
        ascii=False,
        unit='it',
        unit_scale=False,
        rate=None,
        bar_format=None,
        postfix=None,
        unit_divisor=1000,
    )
    _ = result


def test_disp_trim_with_ansi_and_truncation():
    """Pass a string containing an ANSI escape sequence that will be trimmed.
    After trimming, the ANSI code is still present, so the function should
    append the reset sequence ``\x1b[0m`` according to the new logic.
    """
    from tqdm.utils import disp_trim
    # ANSI red foreground, no reset at the end initially.
    data = "\x1b[31mHelloWorld"
    # Trim to a visible length of 5 characters ("Hello").
    result = disp_trim(data, 5)
    _ = result


def test_disp_trim_without_ansi_and_truncation():
    """Pass a plain string that will be trimmed; no ANSI handling should occur.
    The function should simply return the truncated string.
    """
    from tqdm.utils import disp_trim
    data = "HelloWorld"
    result = disp_trim(data, 5)
    _ = result


def test_disp_trim_len_equals_disp_len():
    """When ``len(data) == disp_len(data)`` the function returns ``data[:length]``.
    This path was unchanged but is exercised to ensure the early‑return still
    works with the new implementation.
    """
    from tqdm.utils import disp_trim
    data = "Hello"
    # ``len(data)`` equals ``disp_len(data)`` for a plain string.
    result = disp_trim(data, 3)
    _ = result
