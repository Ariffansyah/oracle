import pytest
from tqdm import _tqdm

# Helper to call format_meter with minimal required arguments
def call_format_meter(n, total, elapsed, **kwargs):
    return _tqdm.tqdm.format_meter(
        n=n,
        total=total,
        elapsed=elapsed,
        ncols=None,
        prefix='',
        ascii=False,
        unit='it',
        unit_scale=kwargs.get('unit_scale', False),
        rate=kwargs.get('rate', None),
        bar_format=None,
        postfix=None,
        unit_divisor=1000,
        **{k: v for k, v in kwargs.items() if k not in ('unit_scale', 'rate')}
    )

def test_format_meter_unit_scale_none_total():
    """unit_scale is a non‑bool/non‑1 value and total is None.
    Before the commit this call succeeded; after the commit it raises TypeError.
    """
    # Parameters chosen to trigger the changed branch
    call_format_meter(n=5, total=None, elapsed=1.0, unit_scale=2)

def test_format_meter_unit_scale_positive_total():
    """unit_scale is a non‑bool/non‑1 value and total is a positive integer.
    The function should return a formatted string.
    """
    result = call_format_meter(n=3, total=10, elapsed=1.2, unit_scale=2)
    # No assertions; the returned value is recorded by the test harness.
    _ = result

def test_format_meter_unit_scale_with_rate():
    """unit_scale scaling should also affect the provided rate.
    This exercises the line ``rate *= unit_scale``.
    """
    result = call_format_meter(n=5, total=20, elapsed=2.0, unit_scale=3, rate=0.5)
    _ = result

def test_format_meter_unit_scale_true():
    """When unit_scale is True the custom scaling branch is skipped.
    This ensures the function still works for the True case.
    """
    result = call_format_meter(n=4, total=8, elapsed=0.8, unit_scale=True)
    _ = result

def test_format_meter_unit_scale_one():
    """When unit_scale is 1 the custom scaling branch is skipped.
    This mirrors the original behaviour for the value 1.
    """
    result = call_format_meter(n=2, total=5, elapsed=0.5, unit_scale=1)
    _ = result
