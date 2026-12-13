import pandas as pd

def test_isocalendar_non_utc_tz():
    idx = pd.date_range(start='2021-01-01', periods=3, tz='Europe/Berlin')
    df = idx.isocalendar()
    _ = df.year.iloc[0]

def test_isocalendar_utc_tz():
    idx = pd.date_range(start='2021-01-01', periods=3, tz='UTC')
    df = idx.isocalendar()
    _ = df.week.iloc[0]

def test_isocalendar_naive():
    idx = pd.date_range(start='2021-01-01', periods=3)
    df = idx.isocalendar()
    _ = df.day.iloc[0]

def test_isocalendar_with_nans():
    idx = pd.DatetimeIndex([pd.Timestamp('2021-01-01'), pd.NaT, pd.Timestamp('2021-01-03')])
    df = idx.isocalendar()
    _ = df.iloc[1,0]
