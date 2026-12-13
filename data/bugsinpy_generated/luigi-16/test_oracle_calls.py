import time
import types
import logging

import pytest

# Import the module under test
import luigi.scheduler as scheduler

# Helper stub classes to simulate the scheduler state and tasks

class StubWorker(scheduler.Worker):
    """A minimal Worker subclass that allows us to set last_active manually."""
    def __init__(self, last_active, worker_id="worker-1"):
        # The original Worker __init__ expects many arguments; we bypass it by
        # directly setting the attributes we need for the prune method.
        self.last_active = last_active
        self.id = worker_id
        # The prune method only uses self.last_active and config, so no other
        # attributes are required.

class StubTask:
    """Simple task object mimicking the attributes used by SimpleTaskState.prune."""
    def __init__(self, task_id, stakeholders=None, status=None, scheduler_disable_time=None,
                 retry=None, remove=None):
        self.id = task_id
        self.stakeholders = stakeholders if stakeholders is not None else []
        self.status = status
        self.scheduler_disable_time = scheduler_disable_time
        self.retry = retry
        self.remove = remove

class StubSimpleTaskState(scheduler.SimpleTaskState):
    """Subclass SimpleTaskState to capture calls to re_enable and set_status."""
    def __init__(self):
        # The base class expects a scheduler argument; we can pass None because
        # the overridden methods do not use it.
        super().__init__(scheduler=None)
        self.re_enabled = []
        self.status_set = []

    def re_enable(self, task, config):  # pragma: no cover – exercised via prune
        self.re_enabled.append((task.id, config))

    def set_status(self, task, new_status, config):  # pragma: no cover – exercised via prune
        self.status_set.append((task.id, new_status, config))

class StubState:
    """A lightweight state object used by CentralPlannerScheduler.prune."""
    def __init__(self, active_tasks, necessary_tasks, prune_results):
        """Create the stub.

        Parameters
        ----------
        active_tasks: list of StubTask – tasks returned by get_active_tasks()
        necessary_tasks: set – ids considered necessary
        prune_results: dict – mapping task.id -> bool indicating the result of
            self.prune(task, config)
        """
        self._active_tasks = active_tasks
        self._necessary_tasks = necessary_tasks
        self._prune_results = prune_results
        self.inactivated = []
        self.failed_dead = []

    def get_active_workers(self):
        return []

    def get_assistants(self):
        return []

    def get_necessary_tasks(self):
        return self._necessary_tasks

    def get_active_tasks(self):
        return self._active_tasks

    def fail_dead_worker_task(self, task, config, assistant_ids):
        # Record the call for sanity checks
        self.failed_dead.append((task.id, config, assistant_ids))

    def prune(self, task, config):
        # Return the pre‑configured result for the given task id
        return self._prune_results.get(task.id, False)

    def inactivate_tasks(self, task_ids):
        self.inactivated.extend(task_ids)

    # The following methods are required by CentralPlannerScheduler but are not
    # exercised in our tests; they can be simple no‑ops.
    def get_active_workers(self):
        return []

    def get_assistants(self):
        return []

    def inactivate_workers(self, worker_ids):
        pass

# ---------------------------------------------------------------------------
# Tests for Worker.prune
# ---------------------------------------------------------------------------

def test_worker_prune_times_out():
    cfg = types.SimpleNamespace(worker_disconnect_delay=10)
    # last_active far enough in the past to trigger timeout
    worker = StubWorker(last_active=time.time() - 20)
    assert worker.prune(cfg) is True

def test_worker_prune_no_timeout():
    cfg = types.SimpleNamespace(worker_disconnect_delay=10)
    worker = StubWorker(last_active=time.time())
    # Should return None (i.e., falsy) when not timed out
    assert worker.prune(cfg) is None

# ---------------------------------------------------------------------------
# Tests for SimpleTaskState.prune
# ---------------------------------------------------------------------------

def test_simple_task_state_prune_sets_remove_timestamp():
    cfg = types.SimpleNamespace(remove_delay=5, disable_persist=0, retry_delay=0)
    task = StubTask(task_id="t1", stakeholders=[])
    state = StubSimpleTaskState()
    # First call should set task.remove to a future timestamp and return False
    result = state.prune(task, cfg)
    assert result is False
    assert isinstance(task.remove, float)
    # The timestamp should be roughly now + cfg.remove_delay
    assert 0 < task.remove - time.time() <= cfg.remove_delay + 1

def test_simple_task_state_prune_removes_when_time_expires():
    cfg = types.SimpleNamespace(remove_delay=0, disable_persist=0, retry_delay=0)
    past = time.time() - 10
    task = StubTask(task_id="t2", stakeholders=[], remove=past)
    state = StubSimpleTaskState()
    result = state.prune(task, cfg)
    assert result is True

def test_simple_task_state_prune_reenable_disabled_task():
    cfg = types.SimpleNamespace(disable_persist=1, remove_delay=0, retry_delay=0)
    # scheduler_disable_time set far enough in the past to exceed disable_persist
    past = time.time() - 10
    task = StubTask(task_id="t3", status=scheduler.DISABLED,
                    scheduler_disable_time=past)
    state = StubSimpleTaskState()
    state.prune(task, cfg)
    # re_enable should have been called exactly once with this task
    assert ("t3", cfg) in state.re_enabled

def test_simple_task_state_prune_failed_task_resets_status():
    cfg = types.SimpleNamespace(retry_delay=0, remove_delay=0, disable_persist=0)
    # retry time already passed
    task = StubTask(task_id="t4", status=scheduler.FAILED, retry=time.time() - 1)
    state = StubSimpleTaskState()
    state.prune(task, cfg)
    # set_status should have been called with PENDING
    assert any(rec[0] == "t4" and rec[1] == scheduler.PENDING for rec in state.status_set)

# ---------------------------------------------------------------------------
# Tests for CentralPlannerScheduler.prune (the changed conditional)
# ---------------------------------------------------------------------------

def make_central_scheduler(state_stub, config_stub):
    """Utility to build a CentralPlannerScheduler with a stubbed _state.

    The constructor of CentralPlannerScheduler expects a Scheduler object; we
    bypass the heavy initialization by creating an instance and then monkey‑
    patching its private _state attribute.
    """
    scheduler_obj = scheduler.CentralPlannerScheduler()
    scheduler_obj._state = state_stub
    scheduler_obj._config = config_stub
    return scheduler_obj

def test_central_prune_removes_task_when_not_necessary_and_prune_true():
    cfg = types.SimpleNamespace(worker_disconnect_delay=0, remove_delay=0,
                               disable_persist=0, retry_delay=0)
    task = StubTask(task_id="removable")
    state = StubState(active_tasks=[task], necessary_tasks=set(), prune_results={"removable": True})
    central = make_central_scheduler(state, cfg)
    central.prune()
    # The task id should be passed to inactivate_tasks
    assert "removable" in state.inactivated

def test_central_prune_does_not_remove_when_prune_false():
    cfg = types.SimpleNamespace(worker_disconnect_delay=0, remove_delay=0,
                               disable_persist=0, retry_delay=0)
    task = StubTask(task_id="keep")
    state = StubState(active_tasks=[task], necessary_tasks=set(), prune_results={"keep": False})
    central = make_central_scheduler(state, cfg)
    central.prune()
    assert "keep" not in state.inactivated

def test_central_prune_does_not_remove_when_task_is_necessary():
    cfg = types.SimpleNamespace(worker_disconnect_delay=0, remove_delay=0,
                               disable_persist=0, retry_delay=0)
    task = StubTask(task_id="essential")
    # Even though prune returns True, the task is in the necessary set
    state = StubState(active_tasks=[task], necessary_tasks={"essential"}, prune_results={"essential": True})
    central = make_central_scheduler(state, cfg)
    central.prune()
    assert "essential" not in state.inactivated

