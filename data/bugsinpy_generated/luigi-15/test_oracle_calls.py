import pytest
from luigi import scheduler as sched

# Constants used by the scheduler
DONE = sched.DONE
DISABLED = sched.DISABLED

class DummyTask:
    """Minimal task object with the attributes accessed by SimpleTaskState."""
    def __init__(self, id, status, deps=None, scheduler_disable_time=None):
        self.id = id
        self.status = status
        self.deps = deps or set()
        # Only set the attribute when a value is provided to mimic the
        # optional presence of ``scheduler_disable_time``.
        if scheduler_disable_time is not None:
            self.scheduler_disable_time = scheduler_disable_time

class TestSimpleTaskState:
    """Calls to ``SimpleTaskState.get_necessary_tasks`` exercising the changed logic.

    No assertions are made – the test harness records arguments, return values
    and any raised exceptions.
    """

    def _make_state(self, tasks):
        """Create a SimpleTaskState subclass that returns *tasks* from ``get_active_tasks``.
        """
        class _State(sched.SimpleTaskState):
            def get_active_tasks(self_inner):
                return tasks
        return _State()

    def test_status_not_done_or_disabled(self):
        # ``status`` is not DONE or DISABLED, so the task should be considered necessary.
        task = DummyTask(id="t1", status="RUNNING", deps={"d1"})
        state = self._make_state([task])
        result = state.get_necessary_tasks()
        _ = result  # silence unused‑variable warning

    def test_scheduler_disable_time_present(self):
        # ``status`` is DONE but ``scheduler_disable_time`` is set, triggering the condition.
        task = DummyTask(id="t2", status=DONE, deps={"d2"}, scheduler_disable_time=123)
        state = self._make_state([task])
        result = state.get_necessary_tasks()
        _ = result

    def test_excluded_task(self):
        # ``status`` is DONE and ``scheduler_disable_time`` is absent – task should be ignored.
        task = DummyTask(id="t3", status=DONE, deps={"d3"})
        state = self._make_state([task])
        result = state.get_necessary_tasks()
        _ = result
