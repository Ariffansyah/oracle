import numpy as np
import tensorflow as tf
from keras.models import Model, _clone_functional_model
from keras.layers import Input, Embedding, Dense, Concatenate


def test_clone_single_input_masking():
    # Build a functional model with a layer that supports masking (Embedding)
    inp = Input(shape=(10,), dtype="int32")
    x = Embedding(input_dim=20, output_dim=4, mask_zero=True)(inp)  # supports_masking=True
    out = Dense(1)(x)
    model = Model(inp, out)
    # Clone the model – this will exercise the code path where
    # layer.compute_mask is called unconditionally for a single input tensor.
    cloned = _clone_functional_model(model)
    # Run a forward pass to ensure the cloned model is functional.
    data = np.random.randint(0, 20, size=(2, 10))
    _ = cloned(data)


def test_clone_multi_input():
    # Build a functional model with two inputs to trigger the multi‑input branch.
    inp1 = Input(shape=(5,))
    inp2 = Input(shape=(5,))
    merged = Concatenate()([inp1, inp2])
    out = Dense(1)(merged)
    model = Model([inp1, inp2], out)
    # Clone the model – this will exercise the code path where
    # layer.compute_mask is called unconditionally for multiple input tensors.
    cloned = _clone_functional_model(model)
    # Run a forward pass.
    data1 = np.random.random((2, 5))
    data2 = np.random.random((2, 5))
    _ = cloned([data1, data2])


def test_clone_with_non_keras_input_tensor():
    # Build a simple functional model.
    inp = Input(shape=(3,))
    out = Dense(1)(inp)
    model = Model(inp, out)
    # Provide a raw NumPy array as an input tensor to trigger the wrapper logic.
    raw_tensor = tf.constant(np.random.random((1, 3)), dtype=tf.float32)
    # The wrapper will create an Input layer around this tensor.
    cloned = _clone_functional_model(model, input_tensors=raw_tensor)
    # Run a forward pass.
    _ = cloned(raw_tensor)
