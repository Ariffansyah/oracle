import numpy as np
import pytest

from keras.models import Sequential
from keras.layers import Dense
from keras.utils import Sequence
from keras import backend as K

# Helper to create a minimal compiled model
def create_model():
    model = Sequential()
    model.add(Dense(1, input_shape=(1,)))
    model.compile(optimizer='sgd', loss='mse')
    return model

# A Sequence that is also an iterator (implements __iter__ and __next__)
class SimpleSequence(Sequence):
    def __len__(self):
        return 1

    def __getitem__(self, idx):
        # Return a single batch of data
        x = np.array([[1.0]])
        y = np.array([[2.0]])
        return x, y

    # Make the Sequence itself an iterator so that ``next`` works after the
    # commit removed the ``iter()`` call.
    def __iter__(self):
        self._called = False
        return self

    def __next__(self):
        if self._called:
            raise StopIteration
        self._called = True
        return self[0]

    # Python 2 compatibility (not needed for the test environment but kept for
    # completeness).
    next = __next__

# A plain generator that yields indefinitely (as expected by ``fit_generator``)
def infinite_generator():
    while True:
        x = np.array([[3.0]])
        y = np.array([[4.0]])
        yield x, y

def test_fit_generator_with_sequence_generator():
    """Fit using a ``Sequence`` that is also an iterator.
    This exercises the code path where the old implementation called ``iter``
    on a ``Sequence`` and the new implementation assigns the ``Sequence``
    directly to ``output_generator``.
    """
    model = create_model()
    seq = SimpleSequence()
    # ``steps_per_epoch`` is left as ``None`` to trigger the branch that sets it
    # based on ``len(seq)``.
    history = model.fit_generator(
        generator=seq,
        steps_per_epoch=None,
        epochs=1,
        verbose=0,
        workers=1,
        use_multiprocessing=False,
    )
    # The function should return a History object without raising.
    assert hasattr(history, 'history')

def test_fit_generator_with_plain_generator():
    """Fit using a plain Python generator.
    This ensures the new direct assignment works for non‑Sequence generators.
    """
    model = create_model()
    gen = infinite_generator()
    history = model.fit_generator(
        generator=gen,
        steps_per_epoch=1,
        epochs=1,
        verbose=0,
        workers=1,
        use_multiprocessing=False,
    )
    assert hasattr(history, 'history')

def test_fit_generator_with_validation_sequence():
    """Fit with validation data provided as a ``Sequence``.
    The commit removed the ``iter`` call for validation data; the test checks
    that the assignment ``validation_generator = validation_data`` works when
    ``validation_data`` is a ``Sequence``.
    """
    model = create_model()
    gen = infinite_generator()
    val_seq = SimpleSequence()
    history = model.fit_generator(
        generator=gen,
        steps_per_epoch=1,
        epochs=1,
        verbose=0,
        validation_data=val_seq,
        validation_steps=1,
        workers=1,
        use_multiprocessing=False,
    )
    assert hasattr(history, 'history')

def test_fit_generator_with_validation_tuple():
    """Fit with validation data provided as a simple tuple.
    This exercises the unchanged branch where ``validation_data`` is not a
    ``Sequence``.
    """
    model = create_model()
    gen = infinite_generator()
    x_val = np.array([[5.0]])
    y_val = np.array([[6.0]])
    history = model.fit_generator(
        generator=gen,
        steps_per_epoch=1,
        epochs=1,
        verbose=0,
        validation_data=(x_val, y_val),
        validation_steps=1,
        workers=1,
        use_multiprocessing=False,
    )
    assert hasattr(history, 'history')
