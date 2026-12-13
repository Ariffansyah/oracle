import pandas as pd


def test_join_multi_return_indexers_false():
    # Create two MultiIndex objects that share the name "a" but differ on other levels.
    mi1 = pd.MultiIndex.from_product([[1, 2], [10, 20]], names=["a", "b"])
    mi2 = pd.MultiIndex.from_product([[1, 2], [100, 200]], names=["a", "c"])
    # Call the private method with return_indexers=False. The commit changed the
    # return value to always be a tuple, so we simply invoke it and let the test
    # harness record the result.
    result = mi1._join_multi(mi2, how="inner", return_indexers=False)
    # The result should be a tuple (joined_index, left_indexer, right_indexer).
    # No assertions are needed; the recording infrastructure will capture the
    # output and any exception.
    _ = result


def test_join_multi_return_indexers_true():
    # Same setup as the previous test but with the default return_indexers=True.
    mi1 = pd.MultiIndex.from_product([[1, 2], [10, 20]], names=["a", "b"])
    mi2 = pd.MultiIndex.from_product([[1, 2], [100, 200]], names=["a", "c"])
    result = mi1._join_multi(mi2, how="inner")
    _ = result
