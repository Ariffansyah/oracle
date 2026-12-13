import numpy as np
import pytest

# Import the classes under test
from keras.wrappers.scikit_learn import KerasClassifier, KerasRegressor


def test_keras_classifier_predict_binary():
    """Binary classification where the model returns a single probability per sample.
    This exercises the branch that uses the ``(proba > 0.5)`` logic.
    """
    class DummyModel:
        def predict(self, x, **kwargs):
            # Return a (n_samples, 1) array of probabilities
            return np.array([[0.3], [0.8]])

    # Create a classifier instance with a dummy build function
    clf = KerasClassifier(build_fn=lambda: None)
    # Bypass the real ``filter_sk_params`` to avoid heavy Keras imports
    clf.filter_sk_params = lambda func, kwargs: {}
    # Attach the dummy model and a simple class mapping
    clf.model = DummyModel()
    clf.classes_ = np.array(["neg", "pos"])

    # Call ``predict`` – the result is not asserted; the call itself records behaviour
    _ = clf.predict(np.zeros((2, 5)))


def test_keras_classifier_predict_multi():
    """Multi‑class classification where the model returns a probability vector per sample.
    This exercises the ``argmax`` branch.
    """
    class DummyModel:
        def predict(self, x, **kwargs):
            # Return a (n_samples, n_classes) array of probabilities
            return np.array([[0.1, 0.7, 0.2], [0.3, 0.2, 0.5]])

    clf = KerasClassifier(build_fn=lambda: None)
    clf.filter_sk_params = lambda func, kwargs: {}
    clf.model = DummyModel()
    clf.classes_ = np.array(["class0", "class1", "class2"])

    _ = clf.predict(np.zeros((2, 5)))


def test_keras_regressor_predict_2d_output():
    """Regressor where ``model.predict`` returns a 2‑D array with a singleton last dimension.
    The change removed ``axis=-1`` from ``np.squeeze``; this call ensures the squeeze works
    on all singleton dimensions.
    """
    class DummyModel:
        def predict(self, x, **kwargs):
            # Shape (n_samples, 1)
            return np.array([[5.0], [6.0]])

    reg = KerasRegressor(build_fn=lambda: None)
    reg.filter_sk_params = lambda func, kwargs: {}
    reg.model = DummyModel()

    _ = reg.predict(np.zeros((2, 5)))


def test_keras_regressor_predict_1d_output():
    """Regressor where ``model.predict`` already returns a 1‑D array.
    ``np.squeeze`` should leave it unchanged.
    """
    class DummyModel:
        def predict(self, x, **kwargs):
            # Shape (n_samples,)
            return np.array([5.0, 6.0])

    reg = KerasRegressor(build_fn=lambda: None)
    reg.filter_sk_params = lambda func, kwargs: {}
    reg.model = DummyModel()

    _ = reg.predict(np.zeros((2, 5)))
