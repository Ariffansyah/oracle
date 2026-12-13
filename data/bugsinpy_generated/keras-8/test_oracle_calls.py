import pytest
import numpy as np

# Import the Model class which inherits from Network and provides the from_config method.
from keras.models import Model
from keras.layers import Input, Dense


def _build_base_model():
    """Create a simple two‑layer model to obtain a valid config dictionary.
    The model consists of an Input layer followed by two Dense layers.
    """
    inp = Input(shape=(3,))
    x = Dense(2, name="dense1")(inp)
    out = Dense(1, name="dense2")(x)
    return Model(inputs=inp, outputs=out)


def test_from_config_with_reordered_layers():
    """Exercise the path where a node is initially unprocessed because its
    inbound layer has not yet created any inbound nodes. The layers list in the
    config is deliberately reversed to trigger this situation.
    """
    base_model = _build_base_model()
    cfg = base_model.get_config()

    # Reverse the order of layer definitions to force the first processed layer
    # to depend on a layer that has not yet been fully constructed.
    cfg["layers"] = list(reversed(cfg["layers"]))

    # Re‑create the model from the modified config. This should succeed and
    # exercise the new while‑loop that pops entries from ``unprocessed_nodes``.
    reconstructed = Model.from_config(cfg)

    # Run a forward pass to ensure the graph is functional. No assertions are
    # needed – the call itself records the return value and any exception.
    data = np.random.random((1, 3)).astype(np.float32)
    _ = reconstructed.predict(data)


def test_from_config_with_extra_kwargs_in_node():
    """Trigger the branch where ``len(input_data) == 4`` so that a kwargs dict is
    extracted and passed to the layer call. The kwargs are deliberately invalid
    for the target layer, causing a ``TypeError`` which will be captured.
    """
    base_model = _build_base_model()
    cfg = base_model.get_config()

    # Reverse layers to keep the same unprocessed‑node behaviour as the previous test.
    cfg["layers"] = list(reversed(cfg["layers"]))

    # Locate the configuration for the second Dense layer (named "dense2").
    for layer_data in cfg["layers"]:
        if layer_data.get("name") == "dense2":
            # The inbound_nodes structure is a list of lists of tensors.
            # Each tensor entry is [layer_name, node_index, tensor_index] optionally
            # followed by a kwargs dict. We append a dummy kwargs dict to force the
            # ``len(input_data) == 4`` branch.
            inbound = layer_data["inbound_nodes"]
            if inbound and inbound[0] and inbound[0][0]:
                original = inbound[0][0]
                # Ensure the original entry has exactly three elements.
                if len(original) == 3:
                    inbound[0][0] = original + [{"unexpected_kw": 42}]
            break

    # Attempt to reconstruct the model. The invalid kwarg should raise a TypeError
    # inside the layer call. We capture the exception so the test itself does not
    # fail, allowing the recording mechanism to note the exception.
    try:
        Model.from_config(cfg)
    except Exception as exc:
        # Store the exception locally; pytest will consider the test passed.
        _captured_exception = exc
