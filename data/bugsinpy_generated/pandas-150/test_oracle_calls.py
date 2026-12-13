import numpy as np
from pandas.core.dtypes import missing


def test_array_equivalent_string_equal():
    """Object/string arrays where all elements match – should return True.
    This exercises the branch where ``is_string_dtype`` is True and the
    ``else`` clause ``if left_value != right_value`` is evaluated but never
    triggers a return.
    """
    left = np.array(["alpha", "beta"], dtype="U")
    right = np.array(["alpha", "beta"], dtype="U")
    # The function should report the arrays as equivalent.
    assert missing.array_equivalent(left, right) is True


def test_array_equivalent_string_inequal():
    """Object/string arrays with a mismatching element – should return False.
    This forces execution of the changed line ``if left_value != right_value``
    inside the ``is_string_dtype`` branch.
    """
    left = np.array(["alpha", "beta"], dtype="U")
    right = np.array(["alpha", "gamma"], dtype="U")
    # The differing second element should cause the function to return False.
    assert missing.array_equivalent(left, right) is False
