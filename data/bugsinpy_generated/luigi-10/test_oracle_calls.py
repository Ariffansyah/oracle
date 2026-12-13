import pytest
from luigi.scheduler import Worker, SimpleTaskState, PENDING, RUNNING

class DummyTask:
    def __init__(self, status, workers=None):
        self.status = status
        self.workers = workers or []

class DummyState:
    def __init__(self, num_pending, pending_tasks):
        self._num_pending = num_pending
        self._pending_tasks = pending_tasks
    def num_pending_tasks(self):
        return self._num_pending
    def get_pending_tasks(self):
        return self._pending_tasks

def test_worker_get_pending_tasks_branch_true():
    # len(self.tasks) < state.num_pending_tasks() -> True branch
    task_pending = DummyTask(PENDING)
    task_done = DummyTask('DONE')
    worker = Worker.__new__(Worker)
    worker.id = 'w1'
    worker.tasks = [task_pending, task_done]
    state = DummyState(num_pending=2, pending_tasks=[])
    result = worker.get_pending_tasks(state)
    # Exhaust the iterator to trigger any lazy evaluation
    list(result)

def test_worker_get_pending_tasks_branch_false():
    # len(self.tasks) >= state.num_pending_tasks() -> False branch (else)
    task1 = DummyTask(PENDING)
    task2 = DummyTask(RUNNING)
    worker = Worker.__new__(Worker)
    worker.id = 'w1'
    worker.tasks = [task1, task2]
    sentinel = ['sentinel']
    state = DummyState(num_pending=1, pending_tasks=sentinel)
    result = worker.get_pending_tasks(state)
    list(result)

def test_simple_task_state_get_pending_tasks():
    sts = SimpleTaskState()
    # Populate internal structure expected by get_pending_tasks
    sts._status_tasks = {
        PENDING: {'t1': DummyTask(PENDING)},
        RUNNING: {'t2': DummyTask(RUNNING)},
        'DONE': {'t3': DummyTask('DONE')}
    }
    result = sts.get_pending_tasks()
    list(result)
