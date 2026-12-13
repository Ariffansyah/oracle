import pytest

# Import the necessary Keras components
from keras.layers.wrappers import Wrapper
from keras.layers import Layer
from keras.utils.generic_utils import object_list_uid


class DummyLayer(Layer):
    """A minimal Layer subclass that records calls to its update and loss methods."""

    def __init__(self):
        super().__init__()
        self.last_inputs_updates = None
        self.last_inputs_losses = None

    def get_updates_for(self, inputs=None):
        # Record the inputs we received and return a deterministic list
        self.last_inputs_updates = inputs
        return [f"update_for_{inputs}"]

    def get_losses_for(self, inputs=None):
        # Record the inputs we received and return a deterministic list
        self.last_inputs_losses = inputs
        return [f"loss_for_{inputs}"]


def test_wrapper_get_updates_for_none():
    """When ``inputs`` is ``None`` the wrapper should forward ``None`` to the inner layer."""
    inner = DummyLayer()
    wrapper = Wrapper(inner)
    # Call the method under test
    result = wrapper.get_updates_for()
    # The inner layer should have received ``None``
    assert inner.last_inputs_updates is None
    # The result should contain the inner layer's update and nothing else
    assert result == ["update_for_None"]


def test_wrapper_get_updates_for_with_mapping():
    """When an input mapping exists the wrapper must use the mapped inputs for the inner layer."""
    inner = DummyLayer()
    wrapper = Wrapper(inner)
    # Prepare a fake input list and a mapped version
    original_inputs = ["orig_input"]
    mapped_inputs = ["mapped_input"]
    # Populate the internal mapping that Wrapper uses
    uid = object_list_uid(original_inputs)
    wrapper._input_map = {uid: mapped_inputs}
    # Call the method under test with the original inputs
    result = wrapper.get_updates_for(original_inputs)
    # The inner layer should have received the *mapped* inputs
    assert inner.last_inputs_updates == mapped_inputs
    # The result should reflect the inner layer's response
    assert result == [f"update_for_{mapped_inputs}"]


def test_wrapper_get_losses_for_none():
    """When ``inputs`` is ``None`` the wrapper should combine inner losses with its own (which are empty)."""
    inner = DummyLayer()
    wrapper = Wrapper(inner)
    result = wrapper.get_losses_for()
    # The inner layer should have been called with ``None``
    assert inner.last_inputs_losses is None
    # The result should be the inner losses only (super returns an empty list)
    assert result == ["loss_for_None"]


def test_wrapper_get_losses_for_non_none():
    """When ``inputs`` is provided the wrapper should delegate directly to ``super`` (Layer)."""
    inner = DummyLayer()
    wrapper = Wrapper(inner)
    # Provide a dummy input; the wrapper's custom branch should not touch the inner layer
    dummy_input = ["some_input"]
    result = wrapper.get_losses_for(dummy_input)
    # The inner layer's ``get_losses_for`` must NOT have been called
    assert inner.last_inputs_losses is None
    # ``Layer.get_losses_for`` (the super implementation) returns an empty list in Keras
    assert result == []
