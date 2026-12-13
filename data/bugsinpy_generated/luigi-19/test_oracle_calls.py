import time

import luigi.scheduler as scheduler

# Import the constants and classes we need
FAILED = scheduler.FAILED
DISABLED = scheduler.DISABLED
DONE = scheduler.DONE
RUNNING = scheduler.RUNNING
SimpleTaskState = scheduler.SimpleTaskState
notifications = scheduler.notifications

# ---------------------------------------------------------------------------
# Helper dummy objects
# ---------------------------------------------------------------------------
class DummyConfig:
    def __init__(self, disable_failures=3, disable_window=60, disable_persist=300):
        self.disable_failures = disable_failures
        self.disable_window = disable_window
        self.disable_persist = disable_persist

class DummyTask:
    """A minimal task object that mimics the attributes used by SimpleTaskState.

    The object records calls to ``add_failure`` and ``re_enable`` so that the
    test runner can capture the side‑effects without raising exceptions.
    """

    def __init__(self, status):
        self.id = "dummy-task"
        self.status = status
        self.scheduler_disable_time = None
        # internal flags used by the helper methods
        self._can_disable = True
        self._excessive = False
        # records for verification (the test runner records them automatically)
        self.add_failure_called = False
        self.re_enabled = False

    # ---------------------------------------------------------------------
    # Methods required by ``SimpleTaskState``
    # ---------------------------------------------------------------------
    def can_disable(self):
        return self._can_disable

    def set_can_disable(self, value: bool):
        self._can_disable = value

    def add_failure(self):
        self.add_failure_called = True

    def has_excessive_failures(self):
        return self._excessive

    def set_excessive(self, value: bool):
        self._excessive = value

    def re_enable(self, *args, **kwargs):
        self.re_enabled = True

# ---------------------------------------------------------------------------
# Patch the email notification to avoid external side‑effects.
# ---------------------------------------------------------------------------
def _noop_send_error_email(subject, body):
    # No‑op replacement for ``notifications.send_error_email``.
    return None

notifications.send_error_email = _noop_send_error_email

# ---------------------------------------------------------------------------
# Test cases – one call per function as required.
# ---------------------------------------------------------------------------

def test_set_status_failed_when_task_already_disabled():
    """Execute the branch that changed:
    ``new_status == FAILED and task.can_disable()`` when ``task.status`` is
    ``DISABLED``.  The old code would have short‑circuited because of the extra
    ``task.status != DISABLED`` check; the new code should call ``add_failure``.
    """
    task = DummyTask(status=DISABLED)
    task.set_can_disable(True)
    task.set_excessive(False)
    cfg = DummyConfig()
    state = SimpleTaskState()
    # The call records the arguments, return value (None) and any side‑effects.
    state.set_status(task, FAILED, config=cfg)


def test_set_status_failed_when_task_running():
    """Execute the same condition but with a non‑disabled status.
    This ensures the normal path (pre‑commit) is still exercised.
    """
    task = DummyTask(status=RUNNING)
    task.set_can_disable(True)
    task.set_excessive(False)
    cfg = DummyConfig()
    state = SimpleTaskState()
    state.set_status(task, FAILED, config=cfg)


def test_set_status_failed_when_cannot_disable():
    """Execute the branch where ``task.can_disable()`` is ``False``.
    The condition should be false and ``add_failure`` must not be called.
    """
    task = DummyTask(status=RUNNING)
    task.set_can_disable(False)
    task.set_excessive(False)
    cfg = DummyConfig()
    state = SimpleTaskState()
    state.set_status(task, FAILED, config=cfg)
