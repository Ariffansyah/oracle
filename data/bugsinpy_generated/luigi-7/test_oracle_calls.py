import pytest
from luigi.scheduler import Scheduler, RUNNING, BATCH_RUNNING, PENDING, DONE, FAILED, SUSPENDED, UNKNOWN, DISABLED


def _setup_scheduler_with_worker():
    """Create a Scheduler instance and register a simple enabled worker.
    Returns the scheduler and the worker id used for the tests.
    """
    scheduler = Scheduler()
    worker_id = "worker_test"
    # _update_worker registers the worker and returns a Worker object; it also marks it enabled by default.
    scheduler._update_worker(worker_id)
    return scheduler, worker_id


def _add_task_to_state(scheduler, task_id, status, worker_running=None, batch_id=None):
    """Create a task with the given status and optionally set ``worker_running`` and ``batch_id``.
    The task is inserted directly into the scheduler state so that ``add_task`` operates on it.
    """
    task = scheduler._make_task(
        task_id=task_id,
        status=status,
        deps=None,
        resources=None,
        priority=0,
        family="",
        module=None,
        params=None,
    )
    if worker_running is not None:
        task.worker_running = worker_running
    if batch_id is not None:
        task.batch_id = batch_id
    # Insert the task into the internal state (setdefault will store it if missing).
    scheduler._state.get_task(task_id, setdefault=task)
    return task


def test_add_task_skips_block_when_running_and_status_pending():
    """When a task is RUNNING and the new status is PENDING, the updated condition should evaluate to ``False``
    and the inner block (which updates history) must be skipped.
    """
    scheduler, worker_id = _setup_scheduler_with_worker()
    task_id = "task_skip"
    # Create a RUNNING task that is already assigned to the same worker.
    _add_task_to_state(scheduler, task_id, RUNNING, worker_running=worker_id)
    # Call add_task with status=PENDING – according to the new logic the block is not entered.
    scheduler.add_task(task_id=task_id, status=PENDING, worker=worker_id)
    # No exception means the path was exercised successfully.


def test_add_task_executes_block_when_running_and_status_not_pending():
    """When a task is RUNNING but the new status is something other than PENDING (e.g., DONE),
    the condition becomes ``True`` and the block that updates the task history should run.
    """
    scheduler, worker_id = _setup_scheduler_with_worker()
    task_id = "task_exec"
    _add_task_to_state(scheduler, task_id, RUNNING, worker_running=worker_id)
    # Use a status that is not PENDING – DONE triggers the block.
    scheduler.add_task(task_id=task_id, status=DONE, worker=worker_id)
    # If the block runs without error the test passes.


def test_add_task_executes_block_when_new_deps_provided():
    """Providing ``new_deps`` forces the condition to be ``True`` regardless of the task status.
    This ensures the newly added ``or new_deps`` part of the condition is exercised.
    """
    scheduler, worker_id = _setup_scheduler_with_worker()
    task_id = "task_newdeps"
    # Create a task that is PENDING – without new_deps the block would be skipped.
    _add_task_to_state(scheduler, task_id, PENDING)
    # Supply new_deps; the block must be executed.
    scheduler.add_task(task_id=task_id, status=PENDING, worker=worker_id, new_deps=["dep1"])
    # Verify that the dependency was added (indirectly confirms the block ran).
    task = scheduler._state.get_task(task_id)
    assert "dep1" in task.deps
