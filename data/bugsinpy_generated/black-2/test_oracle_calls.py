import pytest

# Import the necessary symbols from the project.  The exact import paths may vary
# depending on the version of Black bundled with the repository, but the public
# API provides ``parse_string`` (to obtain a concrete syntax tree) and the
# ``generate_ignored_nodes`` function that we want to exercise.

try:
    # Black 22+ uses ``Mode`` as the configuration object.
    from black import Mode, parse_string, generate_ignored_nodes
    _mode = Mode()
except Exception:  # pragma: no cover – fallback for older Black versions.
    from black import FileMode, parse_string, generate_ignored_nodes
    _mode = FileMode()


def _first_leaf(tree):
    """Return the first ``Leaf`` instance from a lib2to3 tree.

    ``tree.leaves()`` yields all leaf nodes in source order; we simply take the
    first one.  The helper isolates the traversal logic so the test bodies stay
    focused on the behaviour of ``generate_ignored_nodes``.
    """
    return next(tree.leaves())


def test_generate_ignored_nodes_without_fmt_on():
    """When no ``# fmt: on`` comment is present, the generator should yield at
    least one container node.
    """
    src = "x = 1\n"
    tree = parse_string(src, mode=_mode)
    leaf = _first_leaf(tree)
    # Collect all nodes produced by the generator.
    nodes = list(generate_ignored_nodes(leaf))
    # The container of the leaf (a ``simple_stmt`` node) should be yielded.
    assert len(nodes) >= 1


def test_generate_ignored_nodes_stops_at_fmt_on():
    """When a ``# fmt: on`` comment appears in the container's prefix, the
    generator must stop immediately and return an empty iterator.
    """
    src = "# fmt: on\n\nx = 1\n"
    tree = parse_string(src, mode=_mode)
    leaf = _first_leaf(tree)
    nodes = list(generate_ignored_nodes(leaf))
    # Because the container is preceded by ``# fmt: on`` the function returns
    # without yielding any nodes.
    assert nodes == []
