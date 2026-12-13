import builtins
import types
import pytest

# Import the module under test
import luigi.execution_summary as es

# Helper dummy classes
class DummyTask:
    def __init__(self, name, requires=None):
        self.name = name
        self._requires_list = requires or []

    def _requires(self):
        return self._requires_list

    def __repr__(self):
        return f"DummyTask({self.name})"

    def __hash__(self):
        return hash(self.name)

    def __eq__(self, other):
        return isinstance(other, DummyTask) and self.name == other.name

class DummyWorker:
    def __init__(self, task_history=None, external_workers=None):
        # task_history is a list of (task, status, ext) tuples
        self._add_task_history = task_history or []
        # external workers mapping name -> list of tasks (used by _get_external_workers)
        self._external_workers = external_workers or {}

    # The real _get_external_workers implementation is in the module; we will monkey‑patch it in the tests that need it.

# ---------------------------------------------------------------------------
# Test _partition_tasks
# ---------------------------------------------------------------------------
def test_partition_tasks_branches():
    # Create tasks with various statuses and ext flags
    t_done_pending = DummyTask("done_pending")
    t_done_not_pending = DummyTask("done_not_pending")
    t_failed = DummyTask("failed")
    t_pending_ext_false = DummyTask("pending_ext_false")
    t_pending_ext_true = DummyTask("pending_ext_true")

    task_history = [
        (t_done_pending, "DONE", False),
        (t_done_not_pending, "DONE", False),
        (t_failed, "FAILED", False),
        (t_pending_ext_false, "PENDING", False),
        (t_pending_ext_true, "PENDING", True),
    ]

    worker = DummyWorker(task_history=task_history)
    # Call the function – the test harness will record the return value and any side effects.
    es._partition_tasks(worker)

# ---------------------------------------------------------------------------
# Test _depth_first_search – upstream failure detection
# ---------------------------------------------------------------------------
def test_depth_first_search_upstream_failure():
    # Current task depends on a failed task
    failed_task = DummyTask("failed")
    current = DummyTask("current", requires=[failed_task])

    set_tasks = {
        "still_pending_not_ext": {current},
        "failed": {failed_task},
        "upstream_failure": set(),
        "still_pending_ext": set(),
        "upstream_missing_dependency": set(),
        "run_by_other_worker": set(),
        "upstream_run_by_other_worker": set(),
        "scheduling_error": set(),
        "upstream_scheduling_error": set(),
        "not_run": set(),
    }
    visited = set()
    es._depth_first_search(set_tasks, current, visited)

# ---------------------------------------------------------------------------
# Test _depth_first_search – not_run branch (no upstream issues)
# ---------------------------------------------------------------------------
def test_depth_first_search_not_run():
    # Current task has no dependencies and is not in any special set
    current = DummyTask("lonely")

    set_tasks = {
        "still_pending_not_ext": {current},
        "failed": set(),
        "upstream_failure": set(),
        "still_pending_ext": set(),
        "upstream_missing_dependency": set(),
        "run_by_other_worker": set(),
        "upstream_run_by_other_worker": set(),
        "scheduling_error": set(),
        "upstream_scheduling_error": set(),
        "not_run": set(),
    }
    visited = set()
    es._depth_first_search(set_tasks, current, visited)

# ---------------------------------------------------------------------------
# Helper to monkey‑patch internal helpers used by _summary_format
# ---------------------------------------------------------------------------
def _patch_summary_helpers(monkeypatch):
    # Minimal stubs that return simple deterministic values
    monkeypatch.setattr(es, "_group_tasks_by_name_and_status", lambda tasks: {"dummy": tasks})
    monkeypatch.setattr(es, "_get_comments", lambda group_tasks: {k: "" for k in group_tasks})
    monkeypatch.setattr(es, "_get_str", lambda task_dict, flag: "")
    # Ensure the ordered status list contains the keys we will use
    monkeypatch.setattr(es, "_ORDERED_STATUSES", (
        "already_done",
        "completed",
        "failed",
        "scheduling_error",
        "still_pending",
        "still_pending_ext",
        "still_pending_not_ext",
        "not_run",
    ))
    monkeypatch.setattr(es, "_PENDING_SUB_STATUSES", set())
    # Stub external workers helper to return empty dict by default
    monkeypatch.setattr(es, "_get_external_workers", lambda worker: {})

# ---------------------------------------------------------------------------
# Test _summary_format – failed tasks with scheduling error
# ---------------------------------------------------------------------------
def test_summary_format_failed_and_scheduling_error(monkeypatch):
    _patch_summary_helpers(monkeypatch)

    set_tasks = {
        "already_done": set(),
        "completed": set(),
        "failed": {DummyTask("f1")},
        "scheduling_error": {DummyTask("s1")},
        "still_pending_ext": set(),
        "still_pending_not_ext": set(),
        "not_run": set(),
    }
    worker = DummyWorker()
    es._summary_format(set_tasks, worker)

# ---------------------------------------------------------------------------
# Test _summary_format – no problems (happy path)
# ---------------------------------------------------------------------------
def test_summary_format_happy_path(monkeypatch):
    _patch_summary_helpers(monkeypatch)

    set_tasks = {
        "already_done": {DummyTask("a1")},
        "completed": {DummyTask("c1")},
        "failed": set(),
        "scheduling_error": set(),
        "still_pending_ext": set(),
        "still_pending_not_ext": set(),
        "not_run": set(),
    }
    worker = DummyWorker()
    es._summary_format(set_tasks, worker)
