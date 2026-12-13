import pandas as pd
import numpy as np


def test_bin_grouper_recons_codes_normal():
    # Create a simple Series and bin it using pandas.cut
    s = pd.Series([0, 1, 2, 3, 4, 5])
    # Define bins that cover all values
    bins = pd.cut(s, bins=[-1, 2, 5])
    # Group by the binned categories
    grp = s.groupby(bins)
    # The first grouping object is a BinGrouper
    bin_grouper = grp.grouper.groupings[0]
    # Access the recons_codes property – this exercises the new implementation
    _ = bin_grouper.recons_codes


def test_bin_grouper_recons_codes_with_nan():
    # Series containing a NaN value; pd.cut will produce a NaN bin label for it
    s = pd.Series([0, 1, 2, 3, 4, 5, np.nan])
    bins = pd.cut(s, bins=[-1, 2, 5])
    grp = s.groupby(bins)
    bin_grouper = grp.grouper.groupings[0]
    # Access the property to trigger the code path that handles NaN binlabels
    _ = bin_grouper.recons_codes
