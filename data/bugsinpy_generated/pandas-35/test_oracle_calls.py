import pandas as pd


def test_periodindex_engine_access():
    # Create a simple PeriodIndex with monthly frequency
    pi = pd.PeriodIndex(['2020-01', '2020-02'], freq='M')
    # Access the cached _engine property – this triggers the weakref logic
    engine_first = pi._engine
    # Access again to ensure the cache_readonly decorator returns the same object
    engine_second = pi._engine
    # No assertions needed; the test records the call, return values and any exceptions
