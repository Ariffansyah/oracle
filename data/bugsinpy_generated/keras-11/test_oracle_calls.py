import pytest
import warnings
import numpy as np
from keras.engine.training_generator import fit_generator, evaluate_generator, predict_generator
from keras.utils.data_utils import Sequence

# Minimal dummy model compatible with the training_generator functions
class DummyModel:
    def __init__(self):
        self.metrics_names = ["loss"]
        self.stateful_metric_names = []
        self.history = None
        self.stop_training = False
        # attributes that callbacks may read/write
        self.callback_model = None

    def _make_train_function(self):
        pass

    def _make_test_function(self):
        pass

# A simple Sequence implementation
class MySequence(Sequence):
    def __len__(self):
        return 2

    def __getitem__(self, idx):
        # return a dummy batch (numpy array)
        return np.array([idx])

# A plain Python generator (not a Sequence)
def simple_generator():
    while True:
        yield np.array([0])

# ---------------------------------------------------------------------------
# fit_generator tests
# ---------------------------------------------------------------------------

def test_fit_generator_with_sequence_no_workers():
    """Fit with a Sequence generator, workers=0 so no Enqueuer is used."""
    model = DummyModel()
    gen = MySequence()
    # steps_per_epoch is None – allowed because gen is a Sequence
    fit_generator(
        model,
        gen,
        steps_per_epoch=None,
        epochs=1,
        callbacks=[],
        validation_data=None,
        workers=0,
        use_multiprocessing=False,
    )

def test_fit_generator_non_sequence_missing_steps_raises():
    """Non‑Sequence generator with steps_per_epoch=None should raise ValueError."""
    model = DummyModel()
    gen = simple_generator()
    with pytest.raises(ValueError):
        fit_generator(
            model,
            gen,
            steps_per_epoch=None,
            workers=2,
            use_multiprocessing=True,
        )

def test_fit_generator_validation_sequence():
    """Validation data is a Sequence; validation_steps should be inferred."""
    model = DummyModel()
    gen = MySequence()
    val = MySequence()
    fit_generator(
        model,
        gen,
        steps_per_epoch=None,
        validation_data=val,
        validation_steps=None,
        workers=0,
        use_multiprocessing=False,
    )

def test_fit_generator_validation_non_sequence_without_steps_raises():
    """Non‑Sequence validation data without validation_steps should raise ValueError."""
    model = DummyModel()
    gen = MySequence()
    val = simple_generator()
    with pytest.raises(ValueError):
        fit_generator(
            model,
            gen,
            steps_per_epoch=None,
            validation_data=val,
            validation_steps=None,
            workers=1,
            use_multiprocessing=False,
        )

# ---------------------------------------------------------------------------
# evaluate_generator tests
# ---------------------------------------------------------------------------

def test_evaluate_generator_with_sequence():
    model = DummyModel()
    gen = MySequence()
    evaluate_generator(
        model,
        gen,
        steps=None,
        workers=0,
        use_multiprocessing=False,
    )

def test_evaluate_generator_non_sequence_missing_steps_raises():
    model = DummyModel()
    gen = simple_generator()
    with pytest.raises(ValueError):
        evaluate_generator(
            model,
            gen,
            steps=None,
            workers=2,
            use_multiprocessing=True,
        )

# ---------------------------------------------------------------------------
# predict_generator tests
# ---------------------------------------------------------------------------

def test_predict_generator_with_sequence():
    model = DummyModel()
    gen = MySequence()
    predict_generator(
        model,
        gen,
        steps=None,
        workers=0,
        use_multiprocessing=False,
    )

def test_predict_generator_non_sequence_missing_steps_raises():
    model = DummyModel()
    gen = simple_generator()
    with pytest.raises(ValueError):
        predict_generator(
            model,
            gen,
            steps=None,
            workers=2,
            use_multiprocessing=True,
        )
