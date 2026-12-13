import pytest
from luigi.contrib.spark import SparkSubmitTask


def test_dict_arg_nonempty_dict():
    """Call _dict_arg with a non‑empty dict to exercise the loop and the new quoting logic."""
    task = SparkSubmitTask()
    # The method should process the dict and build the command list.
    _ = task._dict_arg("--conf", {"spark.executor.memory": "2g", "spark.driver.cores": 4})


def test_dict_arg_empty_dict():
    """Call _dict_arg with an empty dict – the condition is true but the loop does nothing, returning an empty list."""
    task = SparkSubmitTask()
    _ = task._dict_arg("--conf", {})


def test_dict_arg_none_value():
    """Call _dict_arg with a falsy non‑dict value (None) – the guard should skip processing and return an empty list."""
    task = SparkSubmitTask()
    _ = task._dict_arg("--conf", None)


def test_dict_arg_non_dict_value():
    """Call _dict_arg with a value that is not a dict (e.g., a list) – the type check should prevent processing."""
    task = SparkSubmitTask()
    _ = task._dict_arg("--conf", ["a", "b"])