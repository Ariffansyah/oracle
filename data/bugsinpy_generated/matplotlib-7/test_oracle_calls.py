import numpy as np
import pytest

# Import the LightSource class from the project's matplotlib colors module
from lib.matplotlib.colors import LightSource


def test_shade_rgb_without_mask():
    """Call LightSource.shade_rgb where the hillshade intensity is a plain ndarray.
    This exercises the code path where ``hasattr(intensity, 'mask')`` is False.
    """
    # Simple constant RGB image (2x2 pixels) and flat elevation.
    rgb = np.full((2, 2, 3), 0.5, dtype=float)
    elevation = np.zeros((2, 2), dtype=float)

    # Create a LightSource instance (default parameters are fine).
    ls = LightSource()

    # Monkey‑patch the hillshade method to return an unmasked ndarray.
    def fake_hillshade(elev, vert_exag=1, dx=1, dy=1, fraction=1):
        return np.full(elev.shape, 0.3, dtype=float)

    ls.hillshade = fake_hillshade

    # Invoke the method – we only care that it runs without error.
    result = ls.shade_rgb(rgb, elevation)
    # The result is not used further; the test records the call.
    _ = result


def test_shade_rgb_with_mask():
    """Call LightSource.shade_rgb where the hillshade intensity is a masked array.
    This triggers the branch that checks ``hasattr(intensity, 'mask')``.
    """
    rgb = np.full((2, 2, 3), 0.5, dtype=float)
    elevation = np.zeros((2, 2), dtype=float)

    ls = LightSource()

    # Create a masked intensity array: mask the top‑right and bottom‑left pixels.
    base_intensity = np.full((2, 2), 0.3, dtype=float)
    mask = np.array([[False, True], [True, False]])
    masked_intensity = np.ma.array(base_intensity, mask=mask)

    def fake_hillshade(elev, vert_exag=1, dx=1, dy=1, fraction=1):
        return masked_intensity

    ls.hillshade = fake_hillshade

    # Invoke the method – the masked branch will be exercised.
    result = ls.shade_rgb(rgb, elevation)
    _ = result
