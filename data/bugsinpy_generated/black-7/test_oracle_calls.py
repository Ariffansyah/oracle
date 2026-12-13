import pytest
from lib2to3.pytree import Node, Leaf
from lib2to3.pgen2 import token

# Import the function under test and the symbol table used by Black.
from black import normalize_invisible_parens, syms


def test_normalize_invisible_parens_long_tuple_unpacking():
    """Exercise the code path that used to add invisible parentheses around a
    ``testlist_star_expr`` node at the start of ``node.children``.

    Before the commit this condition set ``check_lpar = True`` which caused
    the subsequent logic to wrap the child in invisible parentheses. After the
    commit the condition was removed, so ``check_lpar`` stays ``False`` and the
    child is left untouched. The test simply invokes the function; the test
    harness records the resulting tree for before/after comparison.
    """
    # Create a ``testlist_star_expr`` node as the first child.
    testlist_node = Node(syms.testlist_star_expr, [])
    # Use a generic parent node type (e.g., ``expr_stmt``) – the exact type is
    # irrelevant for the logic under test.
    parent = Node(syms.expr_stmt, [testlist_node])

    # ``parens_after`` is empty because the removed branch does not depend on it.
    normalize_invisible_parens(parent, set())


def test_normalize_invisible_parens_wrap_invisible():
    """Trigger the generic *wrap‑in‑invisible‑parentheses* branch.

    The first child is a leaf whose value is in ``parens_after``; this sets
    ``check_lpar`` to ``True`` for the next child. The next child is a simple
    ``NAME`` leaf, which is not an ``atom`` node, not a one‑tuple, not an import
    statement, and not a multiline string. Consequently the function wraps this
    leaf in invisible parentheses. The commit changed how the new ``Node`` is
    constructed (removing prefix handling), but the call still exercises the
    same logical branch.
    """
    # Leaf that will activate ``check_lpar`` on the following child.
    trigger_leaf = Leaf(token.LPAR, "(")
    # Simple name leaf that will be wrapped.
    name_leaf = Leaf(token.NAME, "x")
    # Assemble the parent node.
    parent = Node(syms.expr_stmt, [trigger_leaf, name_leaf])

    # ``parens_after`` contains the value of ``trigger_leaf``.
    normalize_invisible_parens(parent, {"("})
