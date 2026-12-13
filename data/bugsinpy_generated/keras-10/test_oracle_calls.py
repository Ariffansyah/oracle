import warnings
import numpy as np
import pytest
from keras.engine import training_utils
from keras import backend as K

standardize_weights = training_utils.standardize_weights


def test_invalid_sample_weight_mode():
    y = np.zeros((2, 3))
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight_mode='invalid')
    assert 'sample_weight_mode' in str(exc.value)


def test_temporal_mode_insufficient_y_dim():
    y = np.zeros((4,))  # 1D
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight_mode='temporal')
    assert 'at least 3D' in str(exc.value)


def test_temporal_mode_invalid_sample_weight_shape():
    y = np.zeros((2, 3, 4))  # 3D, ok for temporal
    sample_weight = np.zeros((2, 3, 4))  # not 2D
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight=sample_weight, sample_weight_mode='temporal')
    assert 'shape' in str(exc.value) and '2D' in str(exc.value)


def test_sample_weight_not_1d_when_no_mode():
    y = np.zeros((2, 3))
    sample_weight = np.zeros((2, 2))  # 2D but mode is None
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight=sample_weight)
    assert '1D' in str(exc.value)


def test_sample_weight_shape_greater_than_y():
    y = np.zeros((2, 3))
    sample_weight = np.zeros((2, 3, 4))
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight=sample_weight)
    assert 'rank less than or equal' in str(exc.value)


def test_sample_weight_broadcast_mismatch():
    y = np.zeros((2, 3))
    sample_weight = np.zeros((3,))  # length matches second dim, not first
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, sample_weight=sample_weight)
    assert 'cannot be broadcast' in str(exc.value)


def test_sample_weight_returns_itself():
    y = np.zeros((4, 5))
    sample_weight = np.arange(4)
    result = standardize_weights(y, sample_weight=sample_weight)
    assert np.array_equal(result, sample_weight)


def test_warning_both_weights():
    y = np.zeros((3, 2))
    sample_weight = np.arange(3)
    class_weight = {0: 1.0, 1: 2.0}
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        result = standardize_weights(y, sample_weight=sample_weight, class_weight=class_weight)
        assert any('Found both `sample_weight` and `class_weight`' in str(wi.message) for wi in w)
    assert np.array_equal(result, sample_weight)


def test_class_weight_dict_simple():
    y = np.array([[0], [1]])
    class_weight = {0: 0.5, 1: 2.0}
    result = standardize_weights(y, class_weight=class_weight)
    expected = np.array([0.5, 2.0])
    assert np.allclose(result, expected)


def test_class_weight_missing_class():
    y = np.array([[0], [1]])
    class_weight = {0: 0.5}
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, class_weight=class_weight)
    assert 'must contain all classes' in str(exc.value)


def test_class_weight_3d_error():
    y = np.zeros((2, 3, 4))
    class_weight = {0: 1.0}
    with pytest.raises(ValueError) as exc:
        standardize_weights(y, class_weight=class_weight)
    assert '`class_weight` not supported' in str(exc.value)


def test_default_ones_sample_weight_mode_none():
    y = np.zeros((5, 10))
    result = standardize_weights(y)
    expected = np.ones((5,), dtype=K.floatx())
    assert np.array_equal(result, expected)


def test_default_ones_temporal_mode():
    y = np.zeros((5, 10, 3))
    result = standardize_weights(y, sample_weight_mode='temporal')
    expected = np.ones((5, 10), dtype=K.floatx())
    assert np.array_equal(result, expected)
