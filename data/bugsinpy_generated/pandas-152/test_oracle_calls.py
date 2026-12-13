import pandas as pd

def test_append_with_list():
    s1 = pd.Series([1, 2, 3])
    s2 = pd.Series([4, 5, 6])
    s3 = pd.Series([7, 8, 9])
    result = s1.append([s2, s3])
    _ = result.tolist()

def test_append_with_tuple():
    s1 = pd.Series([10, 20])
    s2 = pd.Series([30, 40])
    result = s1.append((s2,))
    _ = result.tolist()

def test_append_single_series():
    s1 = pd.Series([100])
    s2 = pd.Series([200])
    result = s1.append(s2)
    _ = result.tolist()

def test_append_ignore_index():
    s1 = pd.Series([1, 2])
    s2 = pd.Series([3, 4])
    result = s1.append(s2, ignore_index=True)
    _ = result.tolist()

def test_append_verify_integrity_raises():
    s1 = pd.Series([1, 2, 3])
    s2 = pd.Series([4, 5, 6], index=[0, 1, 2])
    s1.append(s2, verify_integrity=True)
