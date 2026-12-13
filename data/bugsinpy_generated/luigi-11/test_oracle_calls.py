import pytest
import collections
import itertools
import hashlib
import time
from luigi.scheduler import Scheduler, RUNNING, PENDING, UPSTREAM_DISABLED

# Dummy configuration object
class DummyConfig:
    def __init__(self):
        self.prune_on_get_work = False
        self.worker_disconnect_delay = 0
        # other attributes accessed via self._config can be added as needed

# Dummy worker object
class DummyWorker:
    def __init__(self, worker_id):
        self.id = worker_id
        self.info = {}
        self._trivial = True

    def is_trivial_worker(self, state):
        return self._trivial

    def get_pending_tasks(self, state):
        # The scheduler will call this when the worker is trivial
        return state.pending_tasks

# Dummy task object
class DummyTask:
    def __init__(self, task_id, family, params, status=PENDING, workers=None, resources=None, is_batchable=True):
        self.id = task_id
        self.family = family
        self.params = params
        self.status = status
        self.workers = workers if workers is not None else []
        self.resources = resources
        self._batchable = is_batchable
        self.worker_running = None
        self.time_running = None
        self.module = None
        self.runnable = True

    def is_batchable(self):
        return self._batchable

# Dummy state object that mimics the Scheduler's internal state
class DummyState:
    def __init__(self, pending_tasks):
        self.pending_tasks = pending_tasks
        self.running_tasks = []
        self.workers = {}

    def get_running_tasks(self):
        return self.running_tasks

    def get_pending_tasks(self):
        return self.pending_tasks

    def get_worker(self, worker_id):
        if worker_id not in self.workers:
            self.workers[worker_id] = DummyWorker(worker_id)
        return self.workers[worker_id]

    def get_active_workers(self, last_get_work_gt=None):
        # Return a list containing the single worker for simplicity
        return [self.get_worker('w1')]

    def get_batcher(self, worker_id, family):
        # Return a tuple of (batch_param_names, max_batch_size)
        # We want batching to be possible, so provide a param name that exists in the tasks
        return (['param1'], 2)

    def set_batch_running(self, task, batch_id, worker_id):
        # No‑op for the test
        pass

    def set_status(self, task, status, config):
        task.status = status

# The actual test
def test_get_work_executes_batch_condition():
    """Exercise the part of ``Scheduler.get_work`` that changed in the commit.

    The test creates two pending tasks with the same family. The first task
    becomes ``best_task`` and establishes ``batched_params`` and ``unbatched_params``.
    The second task then satisfies the ``all(...)`` check, causing the code path
    that was modified (removal of ``self._schedulable(task)``) to be executed.
    The test runs on both the pre‑commit and post‑commit versions of the code.
    """

    # Create two tasks that will trigger batching logic
    task1 = DummyTask(
        task_id='t1',
        family='myfamily',
        params={'param1': 'a', 'param2': 5},
        status=PENDING,
        workers=['w1'],
    )
    task2 = DummyTask(
        task_id='t2',
        family='myfamily',
        params={'param1': 'b', 'param2': 5},  # param2 matches unbatched_params of task1
        status=PENDING,
        workers=['w1'],
    )

    dummy_state = DummyState(pending_tasks=[task1, task2])

    # Instantiate the Scheduler and monkey‑patch the internals needed for the test
    scheduler = Scheduler()
    scheduler._config = DummyConfig()
    scheduler._state = dummy_state
    scheduler._used_resources = lambda: collections.defaultdict(int)
    scheduler._rank = lambda task: 0
    scheduler._upstream_status = lambda task_id, table: None  # not UPSTREAM_DISABLED
    scheduler._reset_orphaned_batch_running_tasks = lambda worker_id: None
    scheduler._schedulable = lambda task: True
    scheduler._has_resources = lambda task_res, greedy_res: True
    scheduler.prune = lambda: None

    # Call get_work – the function should run without raising and hit the changed line
    reply = scheduler.get_work(worker='w1')

    # The test does not assert on the reply; the purpose is to ensure the code path is exercised.
    # However, we can perform a lightweight sanity check that a batch was indeed created.
    assert 'batch_id' in reply or reply.get('task_id') == 't1'
