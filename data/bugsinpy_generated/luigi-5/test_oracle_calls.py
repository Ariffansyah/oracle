import builtins
import types
from io import StringIO

import luigi.util as util

# Monkey‑patch the internal decorator used by the util module so that it simply returns the class unchanged.
# This avoids any side‑effects from Luigi's internal wrapping logic while still exercising the code paths.
util.task._task_wraps = lambda cls: cls

# Helper dummy classes -------------------------------------------------------

class DummyBaseTask:
    """A minimal task‑like object providing the methods used by the decorators.

    - ``clone`` returns a tuple so we can inspect the arguments it received.
    - ``get_params`` is supplied by subclasses that represent the *task to inherit*.
    """

    def clone(self, **kwargs):
        # Return the kwargs so the test can assert the correct ``cls`` argument was passed.
        return kwargs


class DummyInheritTask(DummyBaseTask):
    """Represents the task whose parameters are to be inherited.

    It already defines an attribute ``existing`` to test the ``hasattr`` guard.
    """

    existing = "already there"

    @staticmethod
    def get_params():
        # Return a mixture of a new parameter and one that already exists on the target.
        return [("new_param", "new_value"), ("existing", "ignored_value")]


class DummyTarget:
    """Simple stand‑in for Luigi's ``Target`` objects.

    ``open`` returns a file‑like object. For reading we use a ``StringIO``
    containing a known string; for writing we return a fresh ``StringIO`` that
    the test can later inspect.
    """

    def __init__(self, data=""):
        self._data = data
        self._io = None

    def open(self, mode="r"):
        if "r" in mode:
            return StringIO(self._data)
        elif "w" in mode:
            self._io = StringIO()
            return self._io
        else:
            raise ValueError("Unsupported mode")

    def get_written(self):
        return self._io.getvalue() if self._io else ""


# ---------------------------------------------------------------------------
# Test the ``inherits`` decorator
# ---------------------------------------------------------------------------

def test_inherits_wraps_and_clone_parent():
    # The class that will receive the inherited parameters.
    class TargetTask:
        pass

    inherits_decorator = util.inherits(DummyInheritTask)
    Wrapped = inherits_decorator(TargetTask)

    # The returned class must be a subclass of the original ``TargetTask``.
    assert issubclass(Wrapped, TargetTask)

    # The new parameter should have been added as a class attribute.
    assert getattr(Wrapped, "new_param") == "new_value"
    # Existing attribute must remain unchanged.
    assert getattr(Wrapped, "existing") == "already there"

    # ``clone_parent`` should be present and call ``clone`` with the correct ``cls``.
    instance = Wrapped()
    result = instance.clone_parent(extra="arg")
    # ``clone`` returns the kwargs it received; we expect ``cls`` to be ``DummyInheritTask``.
    assert result["cls"] is DummyInheritTask
    assert result["extra"] == "arg"


# ---------------------------------------------------------------------------
# Test the ``requires`` decorator (which builds on ``inherits``)
# ---------------------------------------------------------------------------

def test_requires_wraps_and_requires_calls_clone_parent():
    # Re‑use the ``inherits`` decorator from the previous test.
    inherits_decorator = util.inherits(DummyInheritTask)

    # Build a ``requires`` instance manually, injecting the ``inherits`` decorator.
    requires_decorator = util.requires.__new__(util.requires)
    requires_decorator.inherit_decorator = inherits_decorator

    class BaseTask:
        pass

    Wrapped = requires_decorator(BaseTask)

    # ``Wrapped`` should be a subclass of ``BaseTask`` and also contain ``clone_parent``
    # from the ``inherits`` step.
    assert issubclass(Wrapped, BaseTask)
    assert hasattr(Wrapped, "clone_parent")

    # ``requires`` method must exist and delegate to ``clone_parent``.
    instance = Wrapped()
    # ``clone_parent`` returns a dict; we check that ``requires`` returns the same.
    result = instance.requires()
    assert isinstance(result, dict)
    assert result["cls"] is DummyInheritTask


# ---------------------------------------------------------------------------
# Test the ``copies`` decorator (which builds on ``requires``)
# ---------------------------------------------------------------------------

def test_copies_wraps_and_run_copies_data():
    # Set up the chain: inherits -> requires -> copies.
    inherits_decorator = util.inherits(DummyInheritTask)
    requires_decorator = util.requires.__new__(util.requires)
    requires_decorator.inherit_decorator = inherits_decorator
    copies_decorator = util.copies.__new__(util.copies)
    copies_decorator.requires_decorator = requires_decorator

    class SimpleTask:
        def input(self):
            return DummyTarget(data="line1\nline2\n")

        def output(self):
            return DummyTarget()

    Wrapped = copies_decorator(SimpleTask)

    # ``Wrapped`` should inherit ``requires`` (and thus ``clone_parent``) as well as ``run``.
    assert issubclass(Wrapped, SimpleTask)
    assert hasattr(Wrapped, "run")
    assert hasattr(Wrapped, "requires")

    instance = Wrapped()
    # Execute the ``run`` method which copies input to output.
    instance.run()

    # Verify that the output target received the exact input content.
    output_target = instance.output()
    assert output_target.get_written() == "line1\nline2\n"

    # ``requires`` should still delegate correctly.
    req_result = instance.requires()
    assert isinstance(req_result, dict)
    assert req_result["cls"] is DummyInheritTask
