import tensorflow as tf
import numpy as np
from keras.backend import tensorflow_backend as KTF

# Ensure TF runs in graph mode (as used by the backend implementation)
if hasattr(tf.compat.v1, "disable_eager_execution"):
    tf.compat.v1.disable_eager_execution()


def _run_ctc_batch_cost(y_true, y_pred, input_length, label_length):
    """Utility to build the loss tensor and evaluate it in a session.

    The function mirrors how the backend would be used in a model: it builds the
    loss tensor with the provided inputs and then runs a TF 1.x session to obtain
    the concrete numpy result.  No assertions are made – the test harness will
    record the arguments, return value and any exception.
    """
    loss_tensor = KTF.ctc_batch_cost(y_true, y_pred, input_length, label_length)
    with tf.compat.v1.Session() as sess:
        return sess.run(loss_tensor)


def test_ctc_batch_cost_with_explicit_axis_dimension():
    """Call ``ctc_batch_cost`` where ``input_length`` and ``label_length`` have
    shape ``(samples, 1)`` – the shape used before the commit.  This exercises the
    squeeze operation with an explicit singleton dimension.
    """
    samples = 2
    max_string_length = 3
    time_steps = 4
    num_categories = 5

    # y_true: integer labels, padded with zeros
    y_true_np = np.array([[1, 2, 0], [2, 1, 0]], dtype=np.int32)
    y_true = tf.constant(y_true_np)

    # y_pred: random probabilities (logits will be taken inside the function)
    y_pred_np = np.random.rand(samples, time_steps, num_categories).astype(np.float32)
    y_pred = tf.constant(y_pred_np)

    # input_length and label_length as column vectors (shape (samples, 1))
    input_length_np = np.full((samples, 1), time_steps, dtype=np.int32)
    label_length_np = np.full((samples, 1), 2, dtype=np.int32)
    input_length = tf.constant(input_length_np)
    label_length = tf.constant(label_length_np)

    _ = _run_ctc_batch_cost(y_true, y_pred, input_length, label_length)


def test_ctc_batch_cost_without_singleton_axis():
    """Call ``ctc_batch_cost`` where ``input_length`` and ``label_length`` are
    one‑dimensional vectors (shape ``(samples,)``).  The pre‑commit code would
    have raised an error because ``tf.squeeze(..., axis=-1)`` expects a trailing
    dimension of size 1.  The post‑commit implementation squeezes all singleton
    dimensions, so this call should succeed and exercise the changed line.
    """
    samples = 2
    max_string_length = 3
    time_steps = 4
    num_categories = 5

    y_true_np = np.array([[1, 2, 0], [2, 1, 0]], dtype=np.int32)
    y_true = tf.constant(y_true_np)

    y_pred_np = np.random.rand(samples, time_steps, num_categories).astype(np.float32)
    y_pred = tf.constant(y_pred_np)

    # Provide vectors instead of column matrices
    input_length_np = np.full((samples,), time_steps, dtype=np.int32)
    label_length_np = np.full((samples,), 2, dtype=np.int32)
    input_length = tf.constant(input_length_np)
    label_length = tf.constant(label_length_np)

    _ = _run_ctc_batch_cost(y_true, y_pred, input_length, label_length)
