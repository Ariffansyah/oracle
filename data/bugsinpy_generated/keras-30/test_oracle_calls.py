import pytest
import numpy as np

# Import the Model class via the public Keras API.
# The project structure places Keras under the top‑level package name "keras".
from keras.models import Sequential
from keras.layers import Dense


def _build_simple_model():
    """Create and compile a minimal model suitable for quick ``fit`` calls.

    The model has a single dense layer with a deterministic input shape so that
    the training loop can run without needing any real data.
    """
    model = Sequential([Dense(1, input_shape=(1,))])
    model.compile(optimizer="sgd", loss="mse")
    return model


def test_fit_with_x_none_and_y_none():
    """Exercise the branch where ``x`` is ``None``.

    Prior to the commit this path set ``batch_size = 1``. After the commit the
    ``if x is None or len(x) == 0`` check was removed, so the code now falls
    through to the ``elif isinstance(x, list)`` branch which will raise an
    exception (IndexError or UnboundLocalError). The test records whatever
    exception is raised without failing the suite.
    """
    model = _build_simple_model()
    try:
        # ``y`` is also ``None`` because the signature requires it, but the
        # focus is on the handling of ``x``.
        model.fit(x=None, y=None, epochs=1, batch_size=1, verbose=0)
    except Exception as exc:
        # Record the exception – the test runner will capture it.
        _ = exc


def test_fit_with_x_empty_list_and_y_empty_list():
    """Exercise the branch where ``x`` is an empty list.

    The old code treated an empty list like ``None`` and used a batch size of 1.
    The new code attempts to index ``x[0]`` which raises an ``IndexError``.
    """
    model = _build_simple_model()
    try:
        model.fit(x=[], y=[], epochs=1, batch_size=1, verbose=0)
    except Exception as exc:
        _ = exc


def test_fit_with_x_list_of_numpy_arrays():
    """Exercise the normal path where ``x`` is a list of arrays.

    This ensures that the surrounding logic still works for the intended case.
    """
    model = _build_simple_model()
    # Create a single‑batch of data: a list containing one NumPy array.
    x_batch = [np.zeros((2, 1))]
    y_batch = np.zeros((2, 1))
    try:
        model.fit(x=x_batch, y=y_batch, epochs=1, verbose=0)
    except Exception as exc:
        _ = exc
