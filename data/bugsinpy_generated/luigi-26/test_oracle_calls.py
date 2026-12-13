import os
import tempfile
from unittest import mock
import pytest

# Import the classes and functions we need from the luigi package
from luigi.contrib.hadoop_jar import HadoopJarJobRunner, HadoopJarJobError
import luigi.contrib.hadoop as luigi_hadoop
import luigi.contrib.hdfs as luigi_hdfs
import luigi.contrib.hadoop_jar as luigi_hadoop_jar


class DummyJob:
    """A minimal job object that provides the methods used by HadoopJarJobRunner.run_job."""

    def __init__(self, jar_path=None, ssh_cfg=None, main_val=None, jobconfs=None):
        self._jar_path = jar_path
        self._ssh_cfg = ssh_cfg
        self._main_val = main_val
        self._jobconfs = jobconfs or []

    def jar(self):
        return self._jar_path

    def ssh(self):
        return self._ssh_cfg

    def main(self):
        return self._main_val

    def jobconfs(self):
        return self._jobconfs


def _patch_environment(monkeypatch):
    """Patch external dependencies of run_job so the tests run quickly and safely.

    - ``luigi.contrib.hadoop.run_and_track_hadoop_job`` is replaced with a mock that records the argument list.
    - ``luigi.contrib.hdfs.load_hadoop_cmd`` is replaced with a stub returning an empty list.
    - ``luigi.contrib.hadoop_jar.fix_paths`` is replaced with a stub returning empty temporary‑file list and empty job‑args list.
    """
    # Capture the argument list passed to run_and_track_hadoop_job
    mock_run = mock.Mock()
    monkeypatch.setattr(luigi_hadoop, "run_and_track_hadoop_job", mock_run)

    # Make load_hadoop_cmd return an empty list so the final command is easy to inspect
    monkeypatch.setattr(luigi_hdfs, "load_hadoop_cmd", lambda: [])

    # Make fix_paths a no‑op that returns no temporary files and no extra args
    monkeypatch.setattr(luigi_hadoop_jar, "fix_paths", lambda job: ([], []))

    return mock_run


def test_run_job_raises_when_jar_not_defined(monkeypatch):
    """If ``job.jar()`` returns a falsy value the runner should raise ``HadoopJarJobError``.

    This exercises the branch introduced by the commit where the two checks are combined.
    """
    # No jar path, no SSH configuration
    job = DummyJob(jar_path=None, ssh_cfg=None)
    runner = HadoopJarJobRunner()

    # Patch external calls – they should never be reached because the error is raised early
    _ = _patch_environment(monkeypatch)

    with pytest.raises(HadoopJarJobError) as excinfo:
        runner.run_job(job)
    assert "job jar does not exist" in str(excinfo.value)


def test_run_job_raises_when_jar_file_missing(monkeypatch):
    """If ``job.jar()`` returns a path that does not exist, ``HadoopJarJobError`` is raised.

    This mirrors the second part of the combined condition.
    """
    # Create a temporary path that we immediately delete so it does not exist
    fd, non_existent_path = tempfile.mkstemp()
    os.close(fd)
    os.remove(non_existent_path)

    job = DummyJob(jar_path=non_existent_path, ssh_cfg=None)
    runner = HadoopJarJobRunner()

    mock_run = _patch_environment(monkeypatch)

    with pytest.raises(HadoopJarJobError) as excinfo:
        runner.run_job(job)
    assert "job jar does not exist" in str(excinfo.value)
    # Ensure the external Hadoop runner was never called
    mock_run.assert_not_called()


def test_run_job_successful_path(monkeypatch):
    """When a valid jar path is supplied the runner should invoke the Hadoop command without error.

    The test verifies that the combined condition does **not** raise and that the
    mocked ``run_and_track_hadoop_job`` receives the expected arguments.
    """
    # Create a real temporary file to act as the jar
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        jar_path = tmp.name

    try:
        job = DummyJob(
            jar_path=jar_path,
            ssh_cfg=None,
            main_val="com.example.Main",
            jobconfs=["mapreduce.job.name=test_job"],
        )
        runner = HadoopJarJobRunner()

        mock_run = _patch_environment(monkeypatch)

        # Run the job – it should complete without raising
        runner.run_job(job)

        # Verify that the mocked Hadoop runner was called exactly once
        assert mock_run.call_count == 1
        # Extract the argument list passed to the mock
        args_passed = mock_run.call_args[0][0]
        # The jar path should appear in the argument list after the "jar" keyword
        assert "jar" in args_passed
        assert jar_path in args_passed
        # The main class should also be present
        assert "com.example.Main" in args_passed
        # The job configuration should be prefixed with "-D"
        assert "-Dmapreduce.job.name=test_job" in args_passed
    finally:
        # Clean up the temporary file
        os.remove(jar_path)
