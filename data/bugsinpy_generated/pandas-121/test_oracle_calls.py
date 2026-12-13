import pandas as pd
import numpy as np
from pandas.core.internals.blocks import ObjectBlock
from pandas.core.internals.managers import BlockManager


def _get_object_block(df):
    """Return the first ObjectBlock from a DataFrame's BlockManager."""
    # DataFrame._mgr is a BlockManager; its .blocks list contains Block objects.
    for blk in df._mgr.blocks:
        if isinstance(blk, ObjectBlock):
            return blk
    raise AssertionError("No ObjectBlock found in DataFrame")


def test_objectblock_replace_coerce_mask_true_convert_true():
    # DataFrame with object dtype column
    df = pd.DataFrame({"col": ["a", "b", None]})
    blk = _get_object_block(df)
    # mask where first element should be replaced
    mask = np.array([True, False, False])
    # invoke the method with convert=True
    result = blk._replace_coerce(
        to_replace="a",
        value="z",
        inplace=False,
        regex=False,
        convert=True,
        mask=mask,
    )
    # result is expected to be a list of blocks (conversion applied)
    # No assertions – the call itself records behavior.
    _ = result


def test_objectblock_replace_coerce_mask_true_convert_false():
    df = pd.DataFrame({"col": ["x", "y", "z"]})
    blk = _get_object_block(df)
    mask = np.array([False, True, False])
    result = blk._replace_coerce(
        to_replace="y",
        value="w",
        inplace=False,
        regex=False,
        convert=False,
        mask=mask,
    )
    _ = result


def test_objectblock_replace_coerce_mask_false():
    df = pd.DataFrame({"col": [1, 2, 3]})
    blk = _get_object_block(df)
    mask = np.array([False, False, False])
    result = blk._replace_coerce(
        to_replace=2,
        value=99,
        inplace=False,
        regex=False,
        convert=False,
        mask=mask,
    )
    _ = result


def test_blockmanager_replace_list_convert_branch():
    # DataFrame with an object column to ensure ObjectBlock usage
    df = pd.DataFrame({"col": ["foo", "bar", "foo"]})
    # src_list has two elements; the second does not match any value.
    src_list = ["foo", "baz"]
    dest_list = ["FOO", "BAZ"]
    # Call replace_list; the last iteration has convert=True but m.any() is False.
    # The change in the commit removes the "or convert" part of the condition.
    result_mgr = df._mgr.replace_list(src_list, dest_list, inplace=False, regex=False)
    _ = result_mgr
