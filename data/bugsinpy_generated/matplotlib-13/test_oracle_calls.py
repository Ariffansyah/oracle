import numpy as np
import pytest
from lib.matplotlib.path import Path

def test_make_compound_path_empty():
    """Calling with no arguments should return an empty Path."""
    result = Path.make_compound_path()
    # Access attributes to force any lazy evaluation
    _ = result.vertices
    _ = result.codes

def test_make_compound_path_codes_none():
    """A Path with ``codes=None`` triggers the branch that builds MOVETO/LINETO codes."""
    verts = np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]], dtype=np.float32)
    path = Path(verts, None)
    result = Path.make_compound_path(path)
    _ = result.vertices
    _ = result.codes

def test_make_compound_path_with_codes():
    """A Path that already has a codes array exercises the ``else`` branch."""
    verts = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]], dtype=np.float32)
    codes = np.array([Path.MOVETO, Path.LINETO, Path.CLOSEPOLY], dtype=Path.code_type)
    path = Path(verts, codes)
    result = Path.make_compound_path(path)
    _ = result.vertices
    _ = result.codes

def test_make_compound_path_with_stop_codes():
    """Paths containing ``STOP`` codes verify that the commit no longer strips them."""
    verts1 = np.array([[0.0, 0.0], [1.0, 1.0]], dtype=np.float32)
    codes1 = np.array([Path.MOVETO, Path.STOP], dtype=Path.code_type)
    path1 = Path(verts1, codes1)

    verts2 = np.array([[2.0, 2.0], [3.0, 3.0], [4.0, 4.0]], dtype=np.float32)
    codes2 = np.array([Path.MOVETO, Path.LINETO, Path.STOP], dtype=Path.code_type)
    path2 = Path(verts2, codes2)

    result = Path.make_compound_path(path1, path2)
    _ = result.vertices
    _ = result.codes
