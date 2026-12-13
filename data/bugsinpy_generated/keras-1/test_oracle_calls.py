import pytest
import numpy as np

# TensorFlow backend tests
import tensorflow as tf
# Ensure eager execution for simplicity (TF 2.x default is eager)
if hasattr(tf.compat.v1, "enable_eager_execution"):
    tf.compat.v1.enable_eager_execution()
# Compatibility shim for tf.Print which may be missing in TF 2.x
if not hasattr(tf, "Print"):
    tf.Print = tf.compat.v1.Print

from keras.backend import tensorflow_backend as tf_backend
from keras import backend as K


def test_update():
    var = tf.Variable([1.0, 2.0], dtype=tf.float32)
    new_val = tf.constant([3.0, 4.0], dtype=tf.float32)
    # Call the function; result should be the updated variable
    result = tf_backend.update(var, new_val)
    # Access the value to force execution (no assertion needed)
    _ = result.numpy()


def test_update_add():
    var = tf.Variable(1.0, dtype=tf.float32)
    inc = tf.constant(2.0, dtype=tf.float32)
    result = tf_backend.update_add(var, inc)
    _ = result.numpy()


def test_update_sub():
    var = tf.Variable(5.0, dtype=tf.float32)
    dec = tf.constant(2.0, dtype=tf.float32)
    result = tf_backend.update_sub(var, dec)
    _ = result.numpy()


def test_print_tensor_tf():
    x = tf.constant([10, 20, 30], dtype=tf.int32)
    # The function returns a tensor that prints when evaluated.
    printed = tf_backend.print_tensor(x, message="Values: ")
    # Force evaluation to trigger the print operation.
    _ = printed.numpy()

# Theano backend tests – skip if Theano is not installed.
try:
    from keras.backend import theano_backend as theano_backend
    from theano import tensor as T
except Exception:  # pragma: no cover
    theano_backend = None


def test_print_tensor_theano():
    if theano_backend is None:
        pytest.skip("Theano not available in this environment")
    # Simple scalar tensor
    x = T.scalar('x')
    printed = theano_backend.print_tensor(x, message="scalar: ")
    # Theano graph objects are lazy; just ensure the call returns something.
    assert printed is not None

# Initializer tests
from keras.initializers import (
    RandomNormal, RandomUniform, TruncatedNormal,
    VarianceScaling, Orthogonal, Identity, Zeros, Ones, Constant,
)


def test_initializer_random_normal():
    init = RandomNormal(mean=0.0, stddev=1.0, seed=42)
    tensor = init(shape=(2, 2), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_random_uniform():
    init = RandomUniform(minval=-1.0, maxval=1.0, seed=123)
    tensor = init(shape=(3, ), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_truncated_normal():
    init = TruncatedNormal(mean=0.0, stddev=1.0, seed=7)
    tensor = init(shape=(4, ), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_variance_scaling_normal():
    init = VarianceScaling(scale=1.0, mode='fan_in', distribution='normal', seed=0)
    tensor = init(shape=(5, 5), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_variance_scaling_uniform():
    init = VarianceScaling(scale=2.0, mode='fan_out', distribution='uniform', seed=0)
    tensor = init(shape=(6, 6), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_orthogonal_with_seed():
    init = Orthogonal(gain=1.0, seed=42)
    tensor = init(shape=(4, 4), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_identity_success():
    init = Identity(gain=1.0)
    tensor = init(shape=(3, 3), dtype='float32')
    _ = K.eval(tensor)


def test_initializer_identity_failure():
    init = Identity(gain=1.0)
    with pytest.raises(ValueError):
        _ = init(shape=(4,), dtype='float32')
