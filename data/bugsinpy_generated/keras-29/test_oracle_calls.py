import numpy as np
from keras.models import Model
from keras.layers import Input, Dense
from keras.metrics import Mean


def _build_model():
    """Create a minimal model with a stateful metric.

    The ``Mean`` metric is a subclass of ``Metric`` (which inherits from ``Layer``)
    and therefore has ``stateful=True``. This triggers the code paths that were
    changed in the commit (resetting stateful metrics at the start of each
    epoch/evaluation/prediction).
    """
    inputs = Input(shape=(1,))
    outputs = Dense(1)(inputs)
    model = Model(inputs, outputs)
    # Compile with a stateful metric to exercise the loops that were modified.
    model.compile(optimizer='sgd', loss='mse', metrics=[Mean()])
    return model


def test_fit_stateful_metric_reset():
    """Exercise the ``fit`` method where stateful metrics are reset.

    The model is trained for two epochs so that the reset logic is executed at
    the beginning of each epoch. No assertions are needed – the test simply
    records the arguments, return values and any exceptions raised.
    """
    model = _build_model()
    x = np.zeros((10, 1), dtype=np.float32)
    y = np.zeros((10, 1), dtype=np.float32)
    # ``verbose=0`` keeps the output quiet and ensures the test runs quickly.
    model.fit(x, y, epochs=2, batch_size=5, verbose=0)


def test_evaluate_stateful_metric_reset():
    """Exercise the ``evaluate`` method where stateful metrics are reset.

    The model is evaluated once; the reset logic runs before the evaluation
    loop.
    """
    model = _build_model()
    x = np.zeros((10, 1), dtype=np.float32)
    y = np.zeros((10, 1), dtype=np.float32)
    model.evaluate(x, y, batch_size=5, verbose=0)


def test_predict_stateful_metric_reset():
    """Exercise the ``predict`` method where stateful metrics are reset.

    Even though ``predict`` does not compute metrics, the implementation still
    iterates over ``self.metrics`` and resets any stateful metric layers. This
    test ensures that path is exercised.
    """
    model = _build_model()
    x = np.zeros((10, 1), dtype=np.float32)
    model.predict(x, batch_size=5, verbose=0)
