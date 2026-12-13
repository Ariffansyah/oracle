import pytest
from datetime import datetime

# Import the offset classes from pandas
from pandas.tseries.offsets import BusinessHour, CustomBusinessHour, BusinessDay


def test_business_hour_apply_with_business_day_adjustment():
    """Execute BusinessHour.apply where a business day adjustment is required.
    This triggers the code path where ``bd != 0`` and the original (pre‑commit)
    logic would have used ``BusinessDay`` directly (no custom handling)."""
    # Use a large ``n`` (minutes) so that the adjustment spans multiple business days.
    # 1000 minutes ≈ 16.6 business hours, which is more than one typical 8‑hour day.
    offset = BusinessHour(n=1000)
    # Choose a Monday at 09:00 – a typical business opening time.
    start = datetime(2021, 1, 4, 9, 0, 0)
    # Call ``apply``; the result is recorded by the test harness.
    offset.apply(start)


def test_custom_business_hour_apply_with_business_day_adjustment():
    """Execute CustomBusinessHour.apply where a business day adjustment is required.
    This hits the branch that changed: previously a ``CustomBusinessDay`` was used
    when ``isinstance(self, _CustomMixin)``; after the commit it always uses
    ``BusinessDay``. The test supplies a ``CustomBusinessHour`` with a large ``n``
    to ensure ``bd != 0`` and the adjusted path is exercised.
    """
    # ``CustomBusinessHour`` inherits ``_CustomMixin``; use a large ``n`` to force
    # a multi‑day adjustment.
    offset = CustomBusinessHour(n=1000)
    # Same starting point as above.
    start = datetime(2021, 1, 4, 9, 0, 0)
    offset.apply(start)
