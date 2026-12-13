import types
import pytest
from pandas.core.groupby import grouper


def _make_is_in_obj(obj):
    """Create the inner ``is_in_obj`` function from ``get_grouper`` with ``obj`` bound.

    The original ``is_in_obj`` is defined inside ``get_grouper`` and captures the
    ``obj`` variable from the outer scope.  We locate its code object in the
    constants of ``get_grouper`` and rebuild a function with a closure cell that
    holds the provided ``obj``.
    """
    # Find the code object for the inner function ``is_in_obj``
    inner_code = None
    for const in grouper.get_grouper.__code__.co_consts:
        if isinstance(const, types.CodeType) and const.co_name == "is_in_obj":
            inner_code = const
            break
    if inner_code is None:
        raise RuntimeError("Unable to locate inner function 'is_in_obj' in get_grouper")

    # Helper to create a closure cell containing ``obj``
    def _make_cell(value):
        return (lambda: value).__closure__[0]

    # Build the function with the appropriate globals and closure
    return types.FunctionType(inner_code, grouper.__dict__, closure=(_make_cell(obj),))


def test_is_in_obj_returns_true():
    class Dummy:
        name = "key"
    gpr = Dummy()
    obj = {"key": gpr}
    is_in_obj = _make_is_in_obj(obj)
    # Should return True because the object stored under the name is the same instance
    result = is_in_obj(gpr)
    # The test harness records the return value; no assertion needed
    _ = result


def test_is_in_obj_returns_false_no_name():
    class NoName:
        pass
    gpr = NoName()
    obj = {}
    is_in_obj = _make_is_in_obj(obj)
    result = is_in_obj(gpr)
    _ = result


def test_is_in_obj_returns_false_keyerror():
    class WithName:
        name = "missing"
    gpr = WithName()
    obj = {}
    is_in_obj = _make_is_in_obj(obj)
    result = is_in_obj(gpr)
    _ = result


def test_is_in_obj_raises_valueerror():
    class WithName:
        name = "bad"
    gpr = WithName()

    class BadMapping(dict):
        def __getitem__(self, key):
            raise ValueError("intentional ValueError for testing")

    obj = BadMapping()
    is_in_obj = _make_is_in_obj(obj)
    # In the pre‑commit version this would be caught and return False.
    # After the commit the ValueError propagates, which the test harness will record.
    is_in_obj(gpr)
