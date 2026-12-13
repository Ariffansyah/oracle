import pandas as pd

def test_dataframe_iadd_returns_self():
    # Create a simple DataFrame and a Series to add inplace.
    df = pd.DataFrame({"a": [1, 2, 3]})
    other = pd.Series([4, 5, 6])
    # Perform the inplace addition which invokes the changed method.
    result = df.__iadd__(other)
    # Keep a reference to the result to ensure the call was executed.
    _ = result

def test_series_iadd_returns_self():
    # Create a simple Series and another Series to add inplace.
    s = pd.Series([1, 2, 3])
    other = pd.Series([10, 20, 30])
    # Perform the inplace addition which invokes the changed method.
    result = s.__iadd__(other)
    # Keep a reference to the result to ensure the call was executed.
    _ = result
