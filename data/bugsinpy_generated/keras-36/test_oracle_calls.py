import tensorflow as tf
import numpy as np

# Import the function to test
from keras.backend.tensorflow_backend import separable_conv1d


def _create_test_tensors(data_format='channels_last'):
    """Create simple input and kernel tensors for separable_conv1d.
    Returns x, depthwise_kernel, pointwise_kernel.
    """
    # Parameters
    batch = 1
    steps = 5
    channels = 2
    kernel_size = 3
    depth_multiplier = 1
    filters = 2

    # Input tensor
    if data_format == 'channels_last':
        # shape: (batch, steps, channels)
        x_shape = (batch, steps, channels)
    else:
        # channels_first: (batch, channels, steps)
        x_shape = (batch, channels, steps)
    x = tf.constant(np.arange(np.prod(x_shape), dtype=np.float32).reshape(x_shape))

    # Depthwise kernel shape: (kernel_size, in_channels, depth_multiplier)
    dw_shape = (kernel_size, channels, depth_multiplier)
    depthwise_kernel = tf.constant(np.arange(np.prod(dw_shape), dtype=np.float32).reshape(dw_shape))

    # Pointwise kernel shape: (1, in_channels * depth_multiplier, filters)
    pw_shape = (1, channels * depth_multiplier, filters)
    pointwise_kernel = tf.constant(np.arange(np.prod(pw_shape), dtype=np.float32).reshape(pw_shape))

    return x, depthwise_kernel, pointwise_kernel


def test_separable_conv1d_nhwc():
    """Execute separable_conv1d with data_format='channels_last' (NHWC path)."""
    x, depthwise_kernel, pointwise_kernel = _create_test_tensors('channels_last')
    # Use stride 1 to hit the simple case
    result = separable_conv1d(x, depthwise_kernel, pointwise_kernel, strides=1,
                              padding='valid', data_format='channels_last', dilation_rate=1)
    # Force evaluation (eager mode) – no assertion, just ensure no exception
    _ = result.numpy()


def test_separable_conv1d_nchw():
    """Execute separable_conv1d with data_format='channels_first' (NCHW path)."""
    x, depthwise_kernel, pointwise_kernel = _create_test_tensors('channels_first')
    # Use stride 2 to test non‑default stride handling
    result = separable_conv1d(x, depthwise_kernel, pointwise_kernel, strides=2,
                              padding='same', data_format='channels_first', dilation_rate=1)
    _ = result.numpy()
