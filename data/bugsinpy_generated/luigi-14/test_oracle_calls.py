import time
import types
from luigi import scheduler as sched

# Helper classes to simulate required attributes
class SimpleFailures:
    def __init__(self, first_time=None, count=0):
        self.first_failure_time = first_time
        self._count = count
        self.added = 0

    def num_failures(self):
        return self._count

    def add_failure(self):
        self._count += 1
        self.added += 1

class DummyConfig:
    def __init__(self, disable_failures=None, disable_window=3600, disable_persist=86400):
        self.disable_failures = disable_failures
        self.disable_window = disable_window
        self.disable_persist = disable_persist

# Minimal task creator – bypass __init__
def make_task(**attrs):
    task = sched.Task.__new__(sched.Task)
    # set defaults that the scheduler expects
    task.id = attrs.get('id', 'dummy')
    task.params = {}
    task.status = attrs.get('status', sched.PENDING)
    task.scheduler_disable_time = attrs.get('scheduler_disable_time', None)
    task.disable_failures = attrs.get('disable_failures', None)
    task.disable_hard_timeout = attrs.get('disable_hard_timeout', None)
    task.failures = attrs.get('failures', SimpleFailures())
    task.updated = time.time()
    return task

# Minimal SimpleTaskState creator – use real __init__
def make_state():
    state = sched.SimpleTaskState()
    # initialise the internal dicts for the statuses we will use
    for st in (sched.PENDING, sched.RUNNING, sched.FAILED, sched.DONE, sched.DISABLED):
        state._status_tasks[st] = {}
    return state

# ---------------------------------------------------------------------------
# Tests for Task.has_excessive_failures

def test_has_excessive_failures_hard_timeout_true():
    # first_failure_time set, hard timeout set, and time is past the limit
    past = 1000.0
    task = make_task(
        failures=SimpleFailures(first_time=past, count=0),
        disable_hard_timeout=10,
        disable_failures=None,
    )
    # monkey‑patch time.time to return a value after the timeout
    original_time = time.time
    try:
        time.time = lambda: past + 20
        assert task.has_excessive_failures() is True
    finally:
        time.time = original_time


def test_has_excessive_failures_failure_count_true():
    # no hard timeout, but failures count reaches the limit
    task = make_task(
        failures=SimpleFailures(first_time=None, count=3),
        disable_hard_timeout=None,
        disable_failures=3,
    )
    # Ensure the first condition is skipped
    assert task.has_excessive_failures() is True


def test_has_excessive_failures_none_true():
    # Neither condition triggers – should return False
    task = make_task(
        failures=SimpleFailures(first_time=None, count=0),
        disable_hard_timeout=None,
        disable_failures=None,
    )
    assert task.has_excessive_failures() is False

# ---------------------------------------------------------------------------
# Tests for Task.can_disable

def test_can_disable_either_flag():
    task1 = make_task(disable_failures=5, disable_hard_timeout=None)
    task2 = make_task(disable_failures=None, disable_hard_timeout=30)
    task3 = make_task(disable_failures=None, disable_hard_timeout=None)
    assert task1.can_disable() is True
    assert task2.can_disable() is True
    assert task3.can_disable() is False

# ---------------------------------------------------------------------------
# Tests for SimpleTaskState.set_status – disabling path

def test_set_status_disables_on_excessive_failures(monkeypatch):
    # Prepare a task that will report excessive failures
    failures = SimpleFailures(first_time=1000.0, count=0)
    task = make_task(
        id='t1',
        status=sched.PENDING,
        failures=failures,
        disable_hard_timeout=10,
        disable_failures=None,
    )
    # Force has_excessive_failures to be True by moving time forward
    original_time = time.time
    try:
        time.time = lambda: 1015.0
        state = make_state()
        state._status_tasks[sched.PENDING][task.id] = task
        # Capture the email call
        called = {}
        def fake_send_error_email(subject, body):
            called['subject'] = subject
            called['body'] = body
        monkeypatch.setattr(sched.notifications, 'send_error_email', fake_send_error_email)
        cfg = DummyConfig(disable_failures=5, disable_window=3600, disable_persist=86400)
        state.set_status(task, sched.FAILED, config=cfg)
        # After the call the task should be disabled
        assert task.status == sched.DISABLED
        assert task.scheduler_disable_time is not None
        # Email should have been sent
        assert 'subject' in called and 'DISABLED' in called['subject']
    finally:
        time.time = original_time

# ---------------------------------------------------------------------------
# Tests for SimpleTaskState.set_status – no disabling when can_disable is False

def test_set_status_no_disable_when_cannot(monkeypatch):
    failures = SimpleFailures(first_time=None, count=0)
    task = make_task(
        id='t2',
        status=sched.PENDING,
        failures=failures,
        disable_hard_timeout=None,
        disable_failures=None,
    )
    state = make_state()
    state._status_tasks[sched.PENDING][task.id] = task
    # Replace add_failure to detect if it is called
    called = {'added': False}
    def fake_add_failure():
        called['added'] = True
    task.failures.add_failure = fake_add_failure
    cfg = DummyConfig(disable_failures=5)
    state.set_status(task, sched.FAILED, config=cfg)
    # Since can_disable() is False, add_failure should not be invoked and status stays PENDING
    assert called['added'] is False
    assert task.status == sched.PENDING

# ---------------------------------------------------------------------------
# Tests for SimpleTaskState.set_status – early return when disabling a RUNNING task

def test_set_status_early_return_on_running_disable():
    task = make_task(id='t3', status=sched.RUNNING)
    state = make_state()
    state._status_tasks[sched.RUNNING][task.id] = task
    # Attempt to set DISABLED – should return early and keep status RUNNING
    state.set_status(task, sched.DISABLED)
    assert task.status == sched.RUNNING
    # The internal mapping should still contain the task under RUNNING
    assert task.id in state._status_tasks[sched.RUNNING]
    assert task.id not in state._status_tasks.get(sched.DISABLED, {})
