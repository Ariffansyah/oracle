import collections
import pytest

from luigi import interface, scheduler
from luigi.scheduler import PENDING, RUNNING, FAILED, DONE


def test_create_local_scheduler_returns_central_planner():
    """Factory should return a CentralPlannerScheduler instance without error."""
    factory = interface.WorkerSchedulerFactory()
    sched = factory.create_local_scheduler()
    assert isinstance(sched, scheduler.CentralPlannerScheduler)


def test_worker_last_active_behavior():
    """Worker should keep the provided last_active value (or None)."""
    w_none = scheduler.Worker("w_none")
    assert w_none.last_active is None

    timestamp = 123456.789
    w_val = scheduler.Worker("w_val", last_active=timestamp)
    assert w_val.last_active == timestamp


def test_failures_initialization():
    """Failures should store the window and initialise an empty deque."""
    window = 42.0
    f = scheduler.Failures(window)
    assert f.window == window
    assert isinstance(f.failures, collections.deque)
    assert f.first_failure_time is None


def test_task_initializes_failures_with_disable_window():
    """Task should create a Failures instance using the disable_window argument."""
    task = scheduler.Task(
        task_id="t1",
        status=PENDING,
        deps=[],
        disable_window=7.5,
    )
    assert isinstance(task.failures, scheduler.Failures)
    assert task.failures.window == 7.5


def test_central_planner_get_work_without_prune():
    """Calling get_work should succeed even though the prune flag was removed.

    The reply must contain the expected keys and no exception should be raised.
    """
    factory = interface.WorkerSchedulerFactory()
    central = factory.create_local_scheduler()

    # Insert a minimal worker into the internal state so get_work can find it.
    worker_id = "worker1"
    central._state._active_workers[worker_id] = scheduler.Worker(worker_id, last_active=0)

    # Invoke get_work with only the required 'worker' argument.
    reply = central.get_work(worker=worker_id)

    # Verify the structure of the reply.
    expected_keys = {"n_pending_tasks", "running_tasks", "task_id", "n_unique_pending"}
    assert expected_keys.issubset(reply.keys())
    # The values are not important for this test; we just ensure the call succeeded.
