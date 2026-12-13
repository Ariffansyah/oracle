import pytest
from keras import backend as K
from keras.optimizers import TFOptimizer

class DummyOptimizer:
    def __init__(self):
        self.compute_args = None
        self.compute_kwargs = None
        self.apply_args = None
        self.apply_kwargs = None

    def compute_gradients(self, loss, *args, **kwargs):
        # Record how the method was called.
        self.compute_args = (loss,) + args
        self.compute_kwargs = kwargs
        # The TFOptimizer expects a list of (grad, var) pairs.
        # Use a zero constant as a dummy gradient for each variable.
        if args:
            params = args[0]
        else:
            params = kwargs.get('params', [])
        grads = [(K.constant(0.0), var) for var in params]
        return grads

    def apply_gradients(self, grads, *args, **kwargs):
        self.apply_args = grads
        self.apply_kwargs = kwargs
        # Return a sentinel that will be stored in the updates list.
        return "applied_gradients"

def test_tfoptimizer_get_updates_uses_params_argument():
    # Prepare a dummy loss tensor and two dummy parameters.
    loss = K.constant(1.0)
    param1 = K.variable([1.0])
    param2 = K.variable([2.0])
    params = [param1, param2]

    dummy_opt = DummyOptimizer()
    # TFOptimizer expects a TensorFlow optimizer instance; we give our dummy.
    tf_opt = TFOptimizer(dummy_opt)

    # Call get_updates – this should invoke DummyOptimizer.compute_gradients
    # with the *params* list as the second positional argument (the change).
    updates = tf_opt.get_updates(loss, params)

    # Verify that compute_gradients received the correct positional argument.
    assert tf_opt.optimizer is dummy_opt  # sanity check
    assert dummy_opt.compute_args is not None
    # The first argument is the loss, the second should be the params list.
    assert dummy_opt.compute_args[0] is loss
    assert dummy_opt.compute_args[1] is params

    # Verify that apply_gradients was called with the grads returned from
    # compute_gradients and that the global_step matches the optimizer's
    # iteration variable.
    assert dummy_opt.apply_args is not None
    # The grads list should be the same object that compute_gradients returned.
    expected_grads = [(K.constant(0.0), var) for var in params]
    # Since K.constant creates new tensors each call, we compare lengths and types.
    assert len(dummy_opt.apply_args) == len(expected_grads)
    # The global_step keyword argument should be the TFOptimizer's iterations.
    assert dummy_opt.apply_kwargs.get('global_step') is tf_opt.iterations

    # The returned updates list should contain the iteration increment and the
    # sentinel from apply_gradients.
    assert isinstance(updates, list)
    assert any(u == "applied_gradients" for u in updates)
