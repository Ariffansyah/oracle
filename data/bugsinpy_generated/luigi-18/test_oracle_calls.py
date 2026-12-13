import time
import types
import pytest

# Import the module and the class under test
import luigi.scheduler as scheduler

# Helper to create a dummy task object with required attributes and methods
class DummyTask:
    def __init__(self, task_id, status, scheduler_disable_time=None, can_disable=True, excessive_failures=False):
        self.id = task_id
        self.status = status
        self.scheduler_disable_time = scheduler_disable_time
        self._can_disable = can_disable
        self._excessive_failures = excessive_failures
        self.add_failure_called = False
        self.failure_count = 0

    def can_disable(self):
        return self._can_disable

    def add_failure(self):
        self.add_failure_called = True
        self.failure_count += 1

    def has_excessive_failures(self):
        return self._excessive_failures

# Dummy config object used when new_status == FAILED
class DummyConfig:
    def __init__(self, disable_failures=5, disable_window=60, disable_persist=300):
        self.disable_failures = disable_failures
        self.disable_window = disable_window
        self.disable_persist = disable_persist

# Patch the notifications module to avoid sending real emails and to capture calls
_sent_emails = []

def _fake_send_error_email(subject, body):
    _sent_emails.append((subject, body))

scheduler.notifications.send_error_email = _fake_send_error_email

# ---------------------------------------------------------------------------
# Test 1: When scheduler_disable_time is set and new_status is NOT DISABLED,
# the function should return early and leave the task unchanged.
# ---------------------------------------------------------------------------
def test_set_status_early_return_when_disable_time_and_not_disabled():
    state = scheduler.SimpleTaskState()
    task = DummyTask(task_id="t1", status=scheduler.DONE, scheduler_disable_time=time.time())
    # Populate internal structures so that removal works without KeyError
    state._status_tasks[task.status][task.id] = task

    # Call with a new status that is not DISABLED (e.g., DONE again)
    state.set_status(task, scheduler.DONE)

    # The task should retain its original status and scheduler_disable_time
    assert task.status == scheduler.DONE
    assert task.scheduler_disable_time is not None

# ---------------------------------------------------------------------------
# Test 2: When scheduler_disable_time is set and new_status IS DISABLED,
# the early‑return guard has been removed, so the task should be disabled.
# ---------------------------------------------------------------------------
def test_set_status_allows_disable_when_new_status_is_disabled():
    state = scheduler.SimpleTaskState()
    task = DummyTask(task_id="t2", status=scheduler.DONE, scheduler_disable_time=time.time())
    state._status_tasks[task.status][task.id] = task

    state.set_status(task, scheduler.DISABLED)

    # After the call the task should be DISABLED and the disable time cleared
    assert task.status == scheduler.DISABLED
    assert task.scheduler_disable_time is None

# ---------------------------------------------------------------------------
# Test 3: If the task is RUNNING and the new status is DISABLED, the function
# returns early (unchanged) – this behaviour is unchanged by the commit.
# ---------------------------------------------------------------------------
def test_set_status_no_change_when_running_and_disabled():
    state = scheduler.SimpleTaskState()
    task = DummyTask(task_id="t3", status=scheduler.RUNNING)
    state._status_tasks[task.status][task.id] = task

    state.set_status(task, scheduler.DISABLED)

    assert task.status == scheduler.RUNNING

# ---------------------------------------------------------------------------
# Test 4: FAILED path with excessive failures – should transition to DISABLED
# and record an email notification.
# ---------------------------------------------------------------------------
def test_set_status_failed_excessive_transitions_to_disabled_and_notifies():
    state = scheduler.SimpleTaskState()
    task = DummyTask(
        task_id="t4",
        status=scheduler.PENDING,
        can_disable=True,
        excessive_failures=True,
    )
    state._status_tasks[task.status][task.id] = task
    cfg = DummyConfig()

    state.set_status(task, scheduler.FAILED, config=cfg)

    # The task should now be DISABLED and have a scheduler_disable_time set
    assert task.status == scheduler.DISABLED
    assert isinstance(task.scheduler_disable_time, float)
    # An email should have been recorded
    assert len(_sent_emails) == 1
    subject, body = _sent_emails[0]
    assert "DISABLED" in subject and task.id in subject
    assert "failed" in body and task.id in body

# ---------------------------------------------------------------------------
# Test 5: FAILED path without excessive failures – should stay FAILED.
# ---------------------------------------------------------------------------
def test_set_status_failed_without_excessive_stays_failed():
    state = scheduler.SimpleTaskState()
    task = DummyTask(
        task_id="t5",
        status=scheduler.PENDING,
        can_disable=True,
        excessive_failures=False,
    )
    state._status_tasks[task.status][task.id] = task
    cfg = DummyConfig()

    state.set_status(task, scheduler.FAILED, config=cfg)

    assert task.status == scheduler.FAILED
    # No disable time should be set and no email sent for this test case
    assert task.scheduler_disable_time is None
    # Ensure the email list only contains the previous test's entry
    assert len(_sent_emails) == 1
