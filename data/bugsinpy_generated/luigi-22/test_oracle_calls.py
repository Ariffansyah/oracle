import collections
import os
import tempfile
import time

import pytest

from luigi.scheduler import (
    Failures,
    Task,
    Worker,
    SimpleTaskState,
    CentralPlannerScheduler,
)


def test_failures_init():
    # Initialize Failures with a specific window value
    window = 12.5
    failures = Failures(window)
    # Access attributes to ensure the constructor executed the intended lines
    _ = failures.window
    _ = failures.failures
    _ = failures.first_failure_time


def test_task_init_with_disable_window():
    # Create a Task with a disable_window value to trigger Failures initialization
    task_id = "task_1"
    status = "PENDING"
    deps = None
    disable_window = 30.0
    task = Task(
        task_id=task_id,
        status=status,
        deps=deps,
        resources={},
        priority=0,
        family="",
        module=None,
        params={},
        disable_failures=None,
        disable_window=disable_window,
        disable_hard_timeout=None,
    )
    # Access attributes to ensure the constructor ran
    _ = task.id
    _ = task.failures
    _ = task.failures.window


def test_worker_default_last_active():
    # Worker instantiated without specifying last_active (should be None)
    worker = Worker(worker_id="worker_1")
    _ = worker.id
    _ = worker.last_active
    _ = worker.started


def test_worker_given_last_active():
    # Worker instantiated with an explicit last_active timestamp
    timestamp = time.time() - 100
    worker = Worker(worker_id="worker_2", last_active=timestamp)
    _ = worker.id
    _ = worker.last_active
    _ = worker.started


def test_simple_task_state_init():
    # Use a temporary file path for the state_path argument
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        state_path = tmp.name
    try:
        state = SimpleTaskState(state_path)
        _ = state._state_path
        _ = state._tasks
        _ = state._status_tasks
        _ = state._active_workers
    finally:
        os.unlink(state_path)


def test_central_planner_scheduler_init():
    # Dummy config object with required attributes
    class DummyConfig:
        def __init__(self, path):
            self.state_path = path
            self.record_task_history = False
            self.disable_failures = None
            self.disable_hard_timeout = None
            self.disable_window = 20.0

    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        state_path = tmp.name
    try:
        dummy_config = DummyConfig(state_path)
        scheduler = CentralPlannerScheduler(config=dummy_config, resources={}, task_history_impl=None)
        _ = scheduler._config
        _ = scheduler._state
        _ = scheduler._task_history
        _ = scheduler._resources
        _ = scheduler._make_task
    finally:
        os.unlink(state_path)
