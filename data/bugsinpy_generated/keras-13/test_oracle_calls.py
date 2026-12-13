import builtins
import types
import numpy as np
import pytest

# Import the function to test
from keras.engine import training_generator as tg

# Helper to create a simple Sequence
class DummySequence:
    def __init__(self, data):
        self._data = data

    def __len__(self):
        return len(self._data)

    def __getitem__(self, idx):
        return self._data[idx]

# Minimal mock model that satisfies the attributes used in fit_generator
class DummyModel:
    def __init__(self):
        self.metrics_names = ["loss"]
        self.stateful_metric_names = []
        self.stateful_metric_functions = []
        self.uses_learning_phase = False
        self.callback_model = None
        self.history = None

    def _make_train_function(self):
        pass

    def _make_test_function(self):
        pass

    def train_on_batch(self, x, y, sample_weight=None, class_weight=None):
        # Return a dummy loss value
        return 0.5

    def evaluate_generator(self, generator, steps, workers=0):
        # Record that the generator passed is the one we expect
        # (the test will inspect the patched iter_sequence_infinite call)
        return [0.3]

    def evaluate(self, *args, **kwargs):
        raise RuntimeError("evaluate should not be called in this test")

# Patch utilities inside the training_generator module to avoid side‑effects
# and to capture the argument passed to iter_sequence_infinite.

def test_fit_generator_uses_training_generator_for_validation_when_workers_zero():
    # Prepare a simple training generator (not a Sequence)
    def simple_training_gen():
        # Yield a single batch (x, y)
        x = np.array([[1.0]])
        y = np.array([[1.0]])
        yield (x, y)

    training_gen = simple_training_gen()

    # Validation data is a Sequence – this will trigger the changed branch.
    val_seq = DummySequence([ (np.array([[2.0]]), np.array([[2.0]])) ])

    # Capture the argument passed to iter_sequence_infinite.
    captured = {}
    def fake_iter_sequence_infinite(arg):
        captured["arg"] = arg
        # Return an empty iterator; evaluate_generator will ignore it.
        return iter([])

    # Apply patches.
    original_iter_seq = tg.iter_sequence_infinite
    tg.iter_sequence_infinite = fake_iter_sequence_infinite

    # Ensure that any Enqueuer classes are not used (workers=0 forces the path).
    # Still, replace them with dummies in case the code reaches them.
    class DummyEnqueuer:
        def __init__(self, *args, **kwargs):
            pass
        def start(self, *args, **kwargs):
            pass
        def get(self):
            return iter([])
        def stop(self):
            pass

    tg.OrderedEnqueuer = DummyEnqueuer
    tg.GeneratorEnqueuer = DummyEnqueuer

    # Run fit_generator.
    model = DummyModel()
    tg.fit_generator(
        model=model,
        generator=training_gen,
        steps_per_epoch=1,
        epochs=1,
        verbose=0,
        callbacks=None,
        validation_data=val_seq,
        validation_steps=1,
        workers=0,               # forces the branch with the changed line
        use_multiprocessing=False,
        shuffle=False,
    )

    # Verify that iter_sequence_infinite was called with the training generator,
    # not with the validation Sequence.
    assert captured.get("arg") is training_gen

    # Restore the original function to avoid side‑effects for other tests.
    tg.iter_sequence_infinite = original_iter_seq
