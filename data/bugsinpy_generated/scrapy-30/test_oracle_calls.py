import builtins
import types
import importlib
import inspect
from scrapy import cmdline
from scrapy.utils import testproc
from scrapy.commands import ScrapyCommand
from twisted.internet import defer


def test_iter_command_classes_yields_scrapy_command():
    """Ensure _iter_command_classes works with the new itervalues usage.

    The function iterates over modules returned by ``walk_modules`` and expects
    ``vars(module)`` to provide an ``itervalues`` method.  We monkey‑patch
    ``walk_modules`` to return a dummy module whose ``__dict__`` implements
    ``itervalues`` and contains a subclass of ``ScrapyCommand``.  The test
    verifies that the generator yields the expected class without raising an
    exception.
    """
    # Save original function to restore later
    original_walk_modules = cmdline.walk_modules

    # Create a dummy dict that provides ``itervalues`` (Python 2 style)
    class DummyDict(dict):
        def itervalues(self):
            return iter(self.values())

    # Create a dummy module‑like object
    class DummyModule:
        pass

    dummy_module = DummyModule()
    dummy_module.__name__ = "dummy_mod"
    # Attach a custom __dict__ that has ``itervalues``
    dummy_module.__dict__ = DummyDict()

    # Define a dummy command class that satisfies the checks
    class DummyCommand(ScrapyCommand):
        pass

    dummy_module.__dict__["DummyCommand"] = DummyCommand

    # Monkey‑patch walk_modules to return our dummy module
    cmdline.walk_modules = lambda name: [dummy_module]

    try:
        # Execute the function and collect results
        result = list(cmdline._iter_command_classes("unused_module_name"))
        # The result should contain exactly our DummyCommand class
        assert result == [DummyCommand]
    finally:
        # Restore the original function regardless of test outcome
        cmdline.walk_modules = original_walk_modules


def test_testprocessprotocol_init_sets_string_buffers():
    """Verify that ``TestProcessProtocol.__init__`` initializes ``out`` and ``err``
    as empty strings (not bytes) after the commit.
    """
    tp = testproc.TestProcessProtocol()
    # ``deferred`` should be a Twisted Deferred instance
    assert isinstance(tp.deferred, defer.Deferred)
    # ``out`` and ``err`` must be strings, not bytes
    assert isinstance(tp.out, str)
    assert isinstance(tp.err, str)
    # They should be empty initially
    assert tp.out == ""
    assert tp.err == ""
    # ``exitcode`` should be None initially
    assert tp.exitcode is None
