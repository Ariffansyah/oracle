import json
import queue
import pytest
from luigi import Event
from luigi.worker import TaskProcess, DONE, SUSPENDED, RUNNING

class MockTask:
    """A minimal task object that records events and provides the API used by TaskProcess."""
    def __init__(self):
        self.events = []
        self.task_id = "task1"

    def deps(self):
        # No dependencies for the simple tests
        return []

    def complete(self):
        # Not used in the exercised code path, but required by the interface
        return True

    def trigger_event(self, event, *args):
        # Record the event for later inspection
        self.events.append((event, args))

    def on_success(self):
        # Return a simple serialisable object
        return {"msg": "ok"}

    def on_failure(self, ex):
        # Return a simple serialisable object for failure handling (not exercised here)
        return {"error": str(ex)}

    def __repr__(self):
        return f"<MockTask {self.task_id}>"

def _run_process(task, new_deps_return):
    """Helper that runs TaskProcess with a stubbed _run_get_new_deps.

    Returns the tuple placed on the result queue.
    """
    result_q = queue.Queue()
    # The constructor signature in Luigi is (task, result_queue, worker_id, random_seed)
    proc = TaskProcess(task, result_q, "worker-1", False)
    # Stub the method that fetches new dependencies
    proc._run_get_new_deps = lambda: new_deps_return
    proc.run()
    return result_q.get_nowait()

def test_taskprocess_new_deps_is_none():
    """When _run_get_new_deps returns ``None`` the process should finish with DONE.

    The finally block must fire the PROCESSING_TIME and SUCCESS events and the
    result tuple must contain ``status == DONE`` and ``error_message`` equal to
    ``json.dumps(task.on_success())``.
    """
    task = MockTask()
    task_id, status, error_message, missing, new_deps = _run_process(task, None)

    assert task_id == task.task_id
    assert status == DONE
    assert error_message == json.dumps(task.on_success())
    assert missing == []
    assert new_deps is None

    # Verify that the expected events were emitted (order is not important for this test)
    emitted = {event for event, _ in task.events}
    assert Event.PROCESSING_TIME in emitted
    assert Event.SUCCESS in emitted
    assert Event.START in emitted

def test_taskprocess_new_deps_is_non_none():
    """When _run_get_new_deps returns a non‑None value the process should suspend.

    The finally block must *not* emit PROCESSING_TIME or SUCCESS events because
    the status is ``SUSPENDED``. The result tuple must contain ``status ==
    SUSPENDED`` and an empty error message.
    """
    task = MockTask()
    dummy_deps = ["dummy_dep"]
    task_id, status, error_message, missing, new_deps = _run_process(task, dummy_deps)

    assert task_id == task.task_id
    assert status == SUSPENDED
    assert error_message == ""
    assert missing == []
    assert new_deps == dummy_deps

    # No processing_time or success events should be emitted for a suspended task
    emitted = {event for event, _ in task.events}
    assert Event.PROCESSING_TIME not in emitted
    assert Event.SUCCESS not in emitted
    # START is still emitted before the suspension point
    assert Event.START in emitted
