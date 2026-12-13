import numpy as np
import pandas.core.ops.array_ops as array_ops


def test_na_logical_op_with_ndarray_operand():
    # x is an integer array, y is a boolean array.
    # The custom operation raises TypeError when given ndarray inputs,
    # triggering the fallback to libops.vec_binop which operates on scalars.
    x = np.array([[1, 0], [2, 3]], dtype=int)
    y = np.array([[True, False], [False, True]], dtype=bool)

    def op(a, b):
        # If called with ndarray (the first attempt), raise TypeError to force the fallback.
        if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
            raise TypeError("force fallback to vec_binop")
        # Otherwise operate on scalar Python objects.
        return bool(a) and bool(b)

    # Call the function; any exception will be recorded by the test harness.
    result = array_ops.na_logical_op(x, y, op)
    # No assertions – the test runner records the result and any exception.
    _ = result


def test_na_logical_op_with_scalar_operand():
    # x is an integer array, y is a scalar (non‑NaN).
    # The custom operation raises TypeError for ndarray inputs, causing the
    # scalar fallback path (libops.scalar_binop) to be exercised.
    x = np.array([0, 1, 2, 3], dtype=int)
    y = 1  # scalar integer (non‑NaN)

    def op(a, b):
        if isinstance(a, np.ndarray):
            raise TypeError("force fallback to scalar_binop")
        return bool(a) and bool(b)

    result = array_ops.na_logical_op(x, y, op)
    _ = result
