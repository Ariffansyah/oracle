import pytest
import numpy as np
from keras import backend as K
from keras.engine import training_utils

# Simple loss function for testing: mean squared error

def mse(y_true, y_pred):
    return K.square(y_pred - y_true)

# Helper to create the weighted function
def get_weighted(fn):
    return training_utils.weighted_masked_objective(fn)

def test_weighted_mask_nonzero_mean():
    # y_true and y_pred tensors
    y_true = K.constant([[1.0, 2.0], [3.0, 4.0]])
    y_pred = K.constant([[1.5, 1.8], [2.5, 5.0]])
    # mask with non‑zero mean (0.75)
    mask = K.constant([[1.0, 0.0], [1.0, 1.0]])
    # No sample weights
    weights = None

    weighted = get_weighted(mse)
    result = weighted(y_true, y_pred, weights, mask)
    # Evaluate to trigger the computation and record the result
    K.eval(result)

def test_weighted_mask_zero_mean():
    y_true = K.constant([[0.0, 0.0], [0.0, 0.0]])
    y_pred = K.constant([[1.0, 1.0], [1.0, 1.0]])
    # mask with all zeros – mean is zero, division by zero occurs
    mask = K.constant([[0.0, 0.0], [0.0, 0.0]])
    weights = None

    weighted = get_weighted(mse)
    result = weighted(y_true, y_pred, weights, mask)
    # Evaluate; depending on backend this may produce inf or raise.
    try:
        K.eval(result)
    except Exception:
        # Record the exception path
        pass

def test_weighted_with_weights_and_mask():
    y_true = K.constant([[2.0, 4.0], [6.0, 8.0]])
    y_pred = K.constant([[3.0, 5.0], [7.0, 9.0]])
    mask = K.constant([[1.0, 1.0], [0.0, 1.0]])
    # Sample weights tensor – shape matches batch dimension
    weights = K.constant([1.0, 2.0])

    weighted = get_weighted(mse)
    result = weighted(y_true, y_pred, weights, mask)
    K.eval(result)
