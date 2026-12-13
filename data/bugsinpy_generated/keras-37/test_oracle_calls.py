import numpy as np
import pytest
from keras.layers import RNN, SimpleRNNCell, Input, Bidirectional, Dense, TimeDistributed
from keras import backend as K

# Helper to create a simple RNN layer with a known output dimension
def make_rnn():
    cell = SimpleRNNCell(5)
    return RNN(cell)

# ---------------------------------------------------------------------------
# RNN.__call__ – Keras tensor initial_state (should follow the Keras‑tensor branch)
def test_rnn_call_with_keras_tensor_initial_state():
    rnn = make_rnn()
    # inputs: (batch, timesteps, features)
    inputs = Input(shape=(3, 5))
    # initial_state must be a list of Keras tensors (created via Input)
    init_state = [Input(shape=(5,))]
    # Call the layer – this triggers RNN.__call__
    output = rnn(inputs, initial_state=init_state)
    # The output should be a Keras tensor (has _keras_history)
    assert hasattr(output, "_keras_history")

# RNN.__call__ – non‑Keras tensor initial_state (should follow the non‑Keras branch)
def test_rnn_call_with_non_keras_initial_state():
    rnn = make_rnn()
    inputs = Input(shape=(3, 5))
    # Use a NumPy array as a non‑Keras tensor
    init_state = [np.zeros((1, 5))]
    output = rnn(inputs, initial_state=init_state)
    # Output is still a Keras tensor because the *inputs* are Keras tensors
    assert hasattr(output, "_keras_history")

# RNN.__call__ – mixed Keras / non‑Keras tensors should raise ValueError
def test_rnn_call_mixed_initial_state_raises():
    rnn = make_rnn()
    inputs = Input(shape=(3, 5))
    mixed_state = [Input(shape=(5,)), np.zeros((1, 5))]
    with pytest.raises(ValueError) as exc:
        rnn(inputs, initial_state=mixed_state)
    assert "cannot be specified with a mix of" in str(exc.value)

# ---------------------------------------------------------------------------
# Bidirectional.__call__ validation – passing a non‑list initial_state should raise
def test_bidirectional_initial_state_not_list_raises():
    # SimpleRNN is already an RNN layer; wrap it with Bidirectional
    base = SimpleRNNCell(5)
    rnn_layer = RNN(base)
    bidi = Bidirectional(rnn_layer)
    inputs = Input(shape=(3, 5))
    # Pass a single tensor instead of a list
    bad_state = Input(shape=(5,))
    with pytest.raises(ValueError) as exc:
        bidi(inputs, initial_state=bad_state)
    assert "should be a list" in str(exc.value)

# Bidirectional.__call__ – proper list of Keras tensors should work
def test_bidirectional_call_with_valid_initial_state():
    base = SimpleRNNCell(5)
    rnn_layer = RNN(base)
    bidi = Bidirectional(rnn_layer)
    inputs = Input(shape=(3, 5))
    # Two tensors: one for forward, one for backward
    state_fwd = Input(shape=(5,))
    state_bwd = Input(shape=(5,))
    output = bidi(inputs, initial_state=[state_fwd, state_bwd])
    assert hasattr(output, "_keras_history")

# ---------------------------------------------------------------------------
# TimeDistributed.call – branch where batch size is known (truthy)
def test_timedistributed_call_batch_known():
    inner = Dense(2)
    td = TimeDistributed(inner)
    # Batch size fixed to 2, timesteps=3, features=4
    inputs = Input(batch_shape=(2, 3, 4))
    output = td(inputs)
    # Output shape should be (2, 3, 2)
    assert K.int_shape(output) == (2, 3, 2)

# TimeDistributed.call – branch where batch size is None (falsy)
def test_timedistributed_call_batch_unknown():
    inner = Dense(2)
    td = TimeDistributed(inner)
    inputs = Input(shape=(3, 4))  # batch dimension is None
    output = td(inputs)
    # Output shape should be (None, 3, 2)
    assert K.int_shape(output) == (None, 3, 2)

# ---------------------------------------------------------------------------
# Wrapper.__init__ – exercised indirectly via TimeDistributed and Bidirectional
def test_wrapper_init_sets_layer_attribute():
    inner = Dense(2)
    td = TimeDistributed(inner)
    assert td.layer is inner
    bidi = Bidirectional(RNN(SimpleRNNCell(5)))
    assert bidi.layer is not None
