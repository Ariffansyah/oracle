import numpy as np
from keras.backend import numpy_backend as K

def test_in_top_k():
    # Simple predictions and targets to exercise the removed function.
    predictions = np.array([[0.1, 0.9, 0.2],
                            [0.8, 0.1, 0.3]])
    targets = np.array([1, 0])
    k = 2
    # Try to call the function. Before the commit it exists and returns a bool array;
    # after the commit it is removed and AttributeError is raised.
    func = getattr(K, "in_top_k", None)
    if func is None:
        # This will raise AttributeError, which the test harness records.
        K.in_top_k(predictions, targets, k)  # type: ignore
    else:
        result = func(predictions, targets, k)
        # Use the result to avoid lint warnings; the value is recorded by the harness.
        _ = result
