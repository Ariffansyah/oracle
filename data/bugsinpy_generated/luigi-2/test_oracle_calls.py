import builtins
import types
import pytest
import luigi

# Import the module under test
import luigi.contrib.beam_dataflow as beam_dataflow

# Helper to create a dummy class for monkey‑patching
def _make_dummy_class(name):
    return type(name, (object,), {})


def test_beam_dataflow_job_task_init_invalid():
    """BeamDataflowJobTask.__init__ should raise ValueError when
    ``self.dataflow_params`` is not an instance of DataflowParamKeys.
    """
    class BadTask(beam_dataflow.BeamDataflowJobTask):
        # Provide a dummy abstract method implementation
        def dataflow_executable(self):
            return "executable"
        # Override __init__ to set an invalid dataflow_params before calling super()
        def __init__(self):
            self.dataflow_params = object()  # not a DataflowParamKeys instance
            super().__init__()

    with pytest.raises(ValueError) as exc:
        BadTask()
    assert "dataflow_params must be of type DataflowParamKeys" in str(exc.value)


def test_beam_dataflow_job_task_init_valid():
    """BeamDataflowJobTask.__init__ should succeed when ``dataflow_params``
    is a proper DataflowParamKeys instance.
    """
    # Use the real DataflowParamKeys class from the module
    DataflowParamKeys = beam_dataflow.DataflowParamKeys

    class GoodTask(beam_dataflow.BeamDataflowJobTask):
        dataflow_params = DataflowParamKeys()
        def dataflow_executable(self):
            return "executable"

    # Instantiation must not raise
    task = GoodTask()
    # Verify that the attribute is still the expected type
    assert isinstance(task.dataflow_params, DataflowParamKeys)


def test_get_target_path_local_target():
    """When a ``luigi.LocalTarget`` is passed, the path should be returned unchanged."""
    local = luigi.LocalTarget("/tmp/some_file.txt")
    result = beam_dataflow.BeamDataflowJobTask.get_target_path(local)
    assert result == "/tmp/some_file.txt"


def test_get_target_path_bigquery_target(monkeypatch):
    """When a ``bigquery.BigQueryTarget`` is passed, the function currently
    evaluates the format string but does **not** return it (regression).
    The test confirms the observed behaviour (return ``None``).
    """
    # Create a dummy BigQueryTarget class that mimics the real one for isinstance checks
    DummyBQTarget = _make_dummy_class("DummyBQTarget")
    dummy = DummyBQTarget()
    dummy.project_id = "proj"
    dummy.dataset_id = "ds"
    dummy.table_id = "tbl"

    # Monkey‑patch the module's reference to bigquery.BigQueryTarget
    original_bq_target = getattr(beam_dataflow.bigquery, "BigQueryTarget", None)
    monkeypatch.setattr(beam_dataflow.bigquery, "BigQueryTarget", DummyBQTarget, raising=False)

    result = beam_dataflow.BeamDataflowJobTask.get_target_path(dummy)
    # The function does not return the formatted string after the commit, so we expect None
    assert result is None

    # Restore original class if it existed (handled automatically by monkeypatch fixture)


def test_get_target_path_unsupported_target():
    """Passing an unsupported target type should raise ``ValueError`` with the new message."""
    class UnknownTarget:
        pass

    unknown = UnknownTarget()
    with pytest.raises(ValueError) as exc:
        beam_dataflow.BeamDataflowJobTask.get_target_path(unknown)
    assert str(exc.value) == "Target not supported"
