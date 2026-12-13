import pandas as pd
import numpy as np


def test_get_indexer_positive_step():
    # RangeIndex with a positive step (unchanged branch)
    ri = pd.RangeIndex(start=0, stop=10, step=2)  # values: [0, 2, 4, 6, 8]
    target = [0, 1, 4, 9]
    # Call get_indexer to exercise the positive‑step path
    ri.get_indexer(target)


def test_get_indexer_negative_step():
    # RangeIndex with a negative step (changed else branch)
    ri = pd.RangeIndex(start=5, stop=-1, step=-1)  # values: [5, 4, 3, 2, 1, 0]
    target = [5, 3, 0, -2]
    # Call get_indexer to exercise the reversed‑range computation and the
    # transformation when step != self.step
    ri.get_indexer(target)
