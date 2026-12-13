import warnings
import json
import numpy as np
import pytest

# Import the ReduceLROnPlateau callback from the project's keras package.
# Adjust the import path if the package name differs.
from keras.callbacks import ReduceLROnPlateau
import keras.backend as K

# Helper to temporarily monkey‑patch K.get_value.
class _PatchGetValue:
    def __init__(self, new_func):
        self.new_func = new_func
        self.original = K.get_value
    def __enter__(self):
        K.get_value = self.new_func
    def __exit__(self, exc_type, exc, tb):
        K.get_value = self.original

# Minimal dummy model/optimizer to avoid side‑effects.
class DummyOptimizer:
    def __init__(self, lr=0.1):
        self.lr = lr

class DummyModel:
    def __init__(self):
        self.optimizer = DummyOptimizer()
        self.saved_path = None
        self.saved_weights = False
    def save(self, filepath, overwrite=True):
        self.saved_path = filepath
    def save_weights(self, filepath, overwrite=True):
        self.saved_weights = True

def test_reduce_lr_on_plateau_init_epsilon():
    """Ensure the new ``epsilon`` argument is stored correctly."""
    cb = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2,
                           verbose=0, mode='auto', epsilon=0.07,
                           cooldown=0, min_lr=0.0)
    assert hasattr(cb, 'epsilon')
    assert cb.epsilon == 0.07
    # ``min_delta`` should no longer exist.
    assert not hasattr(cb, 'min_delta')

def test_monitor_op_uses_epsilon():
    """The lambda stored in ``monitor_op`` must use ``epsilon``.

    With ``epsilon=0.1`` and a current value only 0.05 above the best, the
    callback should treat it as *no* improvement.
    """
    cb = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=1,
                           verbose=0, mode='auto', epsilon=0.1,
                           cooldown=0, min_lr=0.0)
    # Simulate the state after the first epoch where the best loss is 1.0.
    cb.best = 1.0
    cb.wait = 0
    cb.model = DummyModel()
    # Patch K.get_value to avoid backend dependencies (not used in this path).
    with _PatchGetValue(lambda x: x):
        # Current loss is 1.05 – improvement is less than epsilon, so should be ignored.
        cb.on_epoch_end(epoch=0, logs={'val_loss': 1.05})
    # Because there was no improvement, ``wait`` should have been incremented.
    assert cb.wait == 1
    # ``best`` must stay unchanged.
    assert cb.best == 1.0

def test_wait_increment_and_lr_reduction_logic():
    """Validate the reordered ``wait`` increment and that learning‑rate reduction
    occurs after the patience threshold is met.
    """
    # Use epsilon=0 so any increase is considered non‑improvement.
    cb = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=1,
                           verbose=0, mode='auto', epsilon=0.0,
                           cooldown=0, min_lr=0.0)
    # Prepare dummy model and patch K.get_value to return a float directly.
    dummy_model = DummyModel()
    cb.model = dummy_model
    with _PatchGetValue(lambda x: x):
        # First epoch – set an initial best value.
        cb.on_epoch_end(epoch=0, logs={'val_loss': 1.0})
        assert cb.best == 1.0
        assert cb.wait == 0
        # Second epoch – worse loss, should increase ``wait`` to 1 but not reduce LR.
        cb.on_epoch_end(epoch=1, logs={'val_loss': 2.0})
        assert cb.wait == 1
        # ``saved_path`` should still be None because LR reduction hasn't happened.
        assert dummy_model.saved_path is None
        # Third epoch – still worse, now ``wait`` >= patience triggers LR reduction.
        cb.on_epoch_end(epoch=2, logs={'val_loss': 2.0})
        # After reduction, ``wait`` is incremented again (to 2).
        assert cb.wait == 2
        # The dummy model's ``save`` method should have been called.
        assert dummy_model.saved_path is not None
        # Verify that the new learning rate would be reduced (factor applied).
        # The callback computes ``new_lr = old_lr * factor`` and calls ``model.save``.
        # Since we don't expose the new LR directly, we just ensure the save path exists.
        assert isinstance(dummy_model.saved_path, str)
