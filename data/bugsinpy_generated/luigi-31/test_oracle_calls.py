import collections
import itertools
import time
import six

import pytest

from luigi.scheduler import CentralPlannerScheduler, PENDING, RUNNING


class DummyWorker:
    def __init__(self, worker_id, info=None):
        self.id = worker_id
        self.info = info or {"workers": 1}

    def __str__(self):
        return f"DummyWorker({self.id})"


class DummyTask:
    def __init__(self, status, workers, resources=None, worker_running=None, task_id="t1"):
        self.status = status
        self.workers = workers  # list of worker ids
        self.resources = resources or {}
        self.worker_running = worker_running
        self.id = task_id
        self.family = "dummy_family"
        self.module = "dummy_module"
        self.params = {}

    def __repr__(self):
        return f"DummyTask(id={self.id}, status={self.status}, workers={self.workers})"


class SimpleState:
    def __init__(self, pending_tasks, active_workers):
        self._pending_tasks = pending_tasks
        self._active_workers = active_workers
        self._workers_by_id = {w.id: w for w in active_workers}

    def get_pending_tasks(self):
        return self._pending_tasks

    def get_active_workers(self):
        return self._active_workers

    def get_worker(self, worker_id):
        return self._workers_by_id.get(worker_id)

    def set_status(self, task, status, config):
        # simple placeholder – record status change on the task object
        task.status = status


class TestScheduler(CentralPlannerScheduler):
    def __init__(self, state):
        # CentralPlannerScheduler expects a config; we can pass an empty dict
        super().__init__(config={})
        self._state = state
        self._config = {}

    # Override methods used inside get_work to simplify logic
    def _used_resources(self):
        return collections.defaultdict(int)

    def _schedulable(self, task):
        return True

    def _has_resources(self, resources, used_resources):
        return True

    def _rank(self):
        # Return a key function that gives the same rank for every task
        return lambda task: 0

    def _update_task_history(self, task_id, status, host=None):
        # No‑op for testing
        pass


def make_scheduler(task, assistant_flag):
    """Utility to build a scheduler with a single pending task.

    The ``assistant_flag`` is only used to decide whether the ``assistant``
    argument passed to ``get_work`` should be True or False; it does not affect
    the internal state.
    """
    worker = DummyWorker("w1")
    state = SimpleState(pending_tasks=[task], active_workers=[worker])
    scheduler = TestScheduler(state)
    return scheduler, worker


def test_get_work_assistant_true_with_empty_workers():
    """When ``assistant=True`` and the task has no workers, the new logic
    should treat the task as *in* the worker set, causing a running‑task entry
    to be added to the reply.
    """
    task = DummyTask(status=RUNNING, workers=[])
    scheduler, worker = make_scheduler(task, assistant_flag=True)
    reply = scheduler.get_work(worker, assistant=True)
    # The changed line makes ``in_workers`` evaluate to True, so the task is
    # considered running for this worker and appears in ``running_tasks``.
    assert len(reply["running_tasks"]) == 1
    assert reply["running_tasks"][0]["task_id"] == task.id


def test_get_work_assistant_false_with_empty_workers():
    """When ``assistant=False`` and the task has no workers, the original and
    new logic both evaluate ``in_workers`` to False, so no running‑task entry
    should be present.
    """
    task = DummyTask(status=RUNNING, workers=[])
    scheduler, worker = make_scheduler(task, assistant_flag=False)
    reply = scheduler.get_work(worker, assistant=False)
    assert len(reply["running_tasks"]) == 0
