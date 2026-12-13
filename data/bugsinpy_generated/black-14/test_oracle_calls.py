import pytest
from lib2to3.pytree import Node, Leaf
from lib2to3 import pygram
from token import NAME, STRING, NEWLINE, COMMA

# Symbols used by lib2to3's grammar
syms = pygram.python_symbols

# Import the function under test from the black package
from black import get_future_imports


def make_simple_stmt(first_child):
    """Create a simple_stmt node whose first child is *first_child*.
    The node type is ``syms.simple_stmt`` and its children list contains the
    provided *first_child* (and nothing else, which is sufficient for the
    ``get_future_imports`` logic)."""
    return Node(syms.simple_stmt, [first_child])


def make_docstring_stmt():
    """Return a ``simple_stmt`` node that represents a module docstring.
    This matches the branch where the function continues scanning.
    """
    doc_leaf = Leaf(STRING, '"module docstring"')
    newline_leaf = Leaf(NEWLINE, "\n")
    # The simple_stmt node contains the docstring leaf followed by a newline.
    return Node(syms.simple_stmt, [doc_leaf, newline_leaf])


def make_import_from(module_name, import_children):
    """Create an ``import_from`` node.

    *module_name* – string name after ``from`` (e.g. ``"__future__"``).
    *import_children* – list of Leaf or Node objects representing the names
    after ``import`` (e.g. ``[Leaf(NAME, "division")]`` or a node of type
    ``syms.import_as_names``).
    """
    from_leaf = Leaf(NAME, "from")
    module_leaf = Leaf(NAME, module_name)
    import_leaf = Leaf(NAME, "import")
    children = [from_leaf, module_leaf, import_leaf] + import_children
    return Node(syms.import_from, children)


def make_import_as_names(*names):
    """Create an ``import_as_names`` node containing the given *names*.
    Each name is a string; the node will contain a Leaf for the name and a
    COMMA leaf between them (except after the last name).
    """
    children = []
    for i, name in enumerate(names):
        children.append(Leaf(NAME, name))
        if i < len(names) - 1:
            children.append(Leaf(COMMA, ","))
    return Node(syms.import_as_names, children)


def make_root(*simple_stmts):
    """Create a top‑level node (e.g., ``file_input``) that holds the given
    ``simple_stmt`` nodes as its children.
    """
    return Node(syms.file_input, list(simple_stmts))


def test_get_future_imports_with_docstring_and_simple_name():
    # Docstring first (continue path), then a future import with a single name.
    doc_stmt = make_docstring_stmt()
    import_from = make_import_from("__future__", [Leaf(NAME, "division")])
    import_stmt = make_simple_stmt(import_from)
    root = make_root(doc_stmt, import_stmt)
    # Call the function – the return value will be recorded by the test harness.
    get_future_imports(root)


def test_get_future_imports_with_import_as_names():
    # Future import where the names are wrapped in an ``import_as_names`` node.
    import_as_names_node = make_import_as_names("division", "print_function")
    import_from = make_import_from("__future__", [import_as_names_node])
    import_stmt = make_simple_stmt(import_from)
    root = make_root(import_stmt)
    get_future_imports(root)


def test_get_future_imports_stops_on_non_future_module():
    # An import_from that does *not* import from __future__ – the function should break.
    import_from = make_import_from("os", [Leaf(NAME, "path")])
    import_stmt = make_simple_stmt(import_from)
    root = make_root(import_stmt)
    get_future_imports(root)


def test_get_future_imports_with_mixed_docstring_and_multiple_imports():
    # Docstring, then a future import with both a leaf name and an import_as_names node.
    doc_stmt = make_docstring_stmt()
    leaf_name = Leaf(NAME, "division")
    import_as_names_node = make_import_as_names("print_function")
    import_from = make_import_from("__future__", [leaf_name, import_as_names_node])
    import_stmt = make_simple_stmt(import_from)
    root = make_root(doc_stmt, import_stmt)
    get_future_imports(root)
