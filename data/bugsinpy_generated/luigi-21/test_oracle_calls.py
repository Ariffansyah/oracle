import pytest
import luigi.interface as luigi_interface

def test_run_with_none_cmdline_args_raises():
    """After the recent change the function no longer substitutes ``None``
    with ``sys.argv[1:]``.  It therefore attempts to call ``insert`` on the
    ``None`` value which should raise an ``AttributeError``.
    """
    with pytest.raises(AttributeError):
        luigi_interface.run(cmdline_args=None)


def test_run_with_list_cmdline_args_uses_dummy_interface(monkeypatch):
    """When a proper list is supplied the function should delegate to the
    ``ArgParseInterface`` (or ``DynamicArgParseInterface``).  We replace those
    classes with a lightweight dummy that records the arguments it receives
    and returns a deterministic result, avoiding any heavy Luigi side‑effects.
    """
    class DummyInterface:
        def __init__(self):
            self.parsed = None
            self.run_called = False

        def parse(self, cmdline_args):
            # Store the received arguments and return an empty task list.
            self.parsed = cmdline_args
            return []

        def run(self, tasks, worker_scheduler_factory):
            # Verify that we got the empty task list and return success.
            assert tasks == []
            self.run_called = True
            return True

    dummy = DummyInterface()
    # Patch both interface classes to return our dummy instance.
    monkeypatch.setattr(luigi_interface, "ArgParseInterface", lambda: dummy)
    monkeypatch.setattr(luigi_interface, "DynamicArgParseInterface", lambda: dummy)

    result = luigi_interface.run(cmdline_args=["--some-arg"])
    assert result is True
    # Ensure the dummy was exercised.
    assert dummy.run_called
    # The dummy should have received the exact list we passed (no modifications).
    assert dummy.parsed == ["--some-arg"]
