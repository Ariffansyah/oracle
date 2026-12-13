import numpy as np
import pytest
from keras.preprocessing.sequence import TimeseriesGenerator


def test_init_start_greater_than_end_no_error():
    """When ``start_index + length`` exceeds ``end_index`` the old code raised,
    the new code should allow construction without error."""
    data = np.arange(5)
    targets = np.arange(5)
    # start_index param 2, length 4 => internal start_index = 6 > end_index (4)
    gen = TimeseriesGenerator(data, targets, length=4, start_index=2)
    assert isinstance(gen, TimeseriesGenerator)


def test_len_computation():
    """Validate the new ``__len__`` formula matches the expected ceiling value."""
    data = np.arange(10)
    targets = np.arange(10)
    gen = TimeseriesGenerator(
        data,
        targets,
        length=2,
        batch_size=3,
        stride=2,
        shuffle=False,
    )
    # Expected length according to the new implementation
    expected = int(np.ceil((gen.end_index - gen.start_index) / (gen.batch_size * gen.stride)))
    assert len(gen) == expected
    # For the concrete numbers used above the expected value is 2
    assert expected == 2


def test_getitem_without_shuffle():
    """When ``shuffle=False`` the row indices are generated with ``np.arange``
    using an exclusive ``end_index``. This test checks the exact rows and the
    resulting samples/targets."""
    # Shape (6, 1) so each sample is a column vector
    data = np.arange(6).reshape((6, 1))
    targets = np.arange(6)
    gen = TimeseriesGenerator(
        data,
        targets,
        length=1,
        batch_size=2,
        stride=1,
        shuffle=False,
    )
    # With the parameters above: start_index = 0 + 1 = 1, end_index = 5
    # index 0 -> i = 1, rows = [1, 2]
    samples, t = gen[0]
    # samples shape (batch, length, ...) -> (2, 1, 1)
    np.testing.assert_array_equal(samples.squeeze(), np.array([1, 2]))
    np.testing.assert_array_equal(t, np.array([1, 2]))


def test_getitem_reverse():
    """When ``reverse=True`` the time dimension of the samples is reversed.
    This test confirms that behaviour for a single‑sample batch."""
    data = np.arange(6).reshape((6, 1))
    targets = np.arange(6)
    gen = TimeseriesGenerator(
        data,
        targets,
        length=2,
        batch_size=1,
        stride=1,
        shuffle=False,
        reverse=True,
    )
    # start_index = 0 + 2 = 2, end_index = 5
    # index 0 -> i = 2, rows = [2]
    samples, t = gen[0]
    # Original (non‑reversed) sample would be data[0:2] = [[0], [1]]
    # After reversal it should be [[1], [0]]
    np.testing.assert_array_equal(samples.squeeze(), np.array([1, 0]))
    np.testing.assert_array_equal(t, np.array([2]))
