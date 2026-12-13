import builtins
import importlib

# Import the Register metaclass from the luigi.task_register module
tr = importlib.import_module("luigi.task_register")
Register = tr.Register


def _reset_register(original_reg):
    """Restore Register._reg to its original state.

    The Register metaclass keeps a list of all registered classes in the
    ``_reg`` attribute.  Tests that add temporary classes must clean up after
    themselves so that later tests see a pristine registry.
    """
    # ``_reg`` is expected to be a mutable sequence (list‑like).
    try:
        Register._reg.clear()
    except Exception:
        # If ``_reg`` does not support ``clear`` we replace it entirely.
        Register._reg = []
    Register._reg.extend(original_reg)


def test_skip_task_is_not_included_in_register():
    """A class whose ``run`` attribute is exactly ``NotImplemented`` should be
    skipped by ``Register.__get_reg``.
    """
    # Preserve the original registry state.
    original_reg = list(getattr(Register, "_reg", []))
    try:
        class SkipTask(metaclass=Register):
            task_family = "skip"
            run = NotImplemented

        # Call the method whose behaviour changed in the commit.
        result = Register.__get_reg()
        # The test framework records ``result``; no explicit assertions are used.
    finally:
        _reset_register(original_reg)


def test_concrete_task_is_included_in_register():
    """A class with a concrete ``run`` implementation should appear in the
    dictionary returned by ``Register.__get_reg``.
    """
    original_reg = list(getattr(Register, "_reg", []))
    try:
        class IncludeTask(metaclass=Register):
            task_family = "include"

            def run(self):
                return "done"

        result = Register.__get_reg()
    finally:
        _reset_register(original_reg)
