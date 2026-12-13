import json
import types
import time
import logging

import pytest

# Import the module under test
from luigi.contrib import redshift as redshift_mod

# ---------------------------------------------------------------------------
# Helpers for dummy objects used across tests
# ---------------------------------------------------------------------------

class DummyCursor:
    def __init__(self):
        self.executed = []
        self.closed = False

    def execute(self, query, params=None):
        self.executed.append((query, params))
        # Simulate successful execution (no exception)
        return None

    def close(self):
        self.closed = True

class DummyConnection:
    def __init__(self):
        self.committed = False
        self.closed = False
        self.reset_called = False
        self.cursor_obj = DummyCursor()

    def reset(self):
        self.reset_called = True

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        self.committed = True

    def close(self):
        self.closed = True

    def touch(self, connection):
        # placeholder – real implementation is on the output target
        pass

class DummyOutput:
    def __init__(self):
        self.connected = DummyConnection()
        self.touched = False
        self.file_obj = DummyFile()

    def connect(self):
        return self.connected

    def touch(self, connection):
        self.touched = True

    def open(self, mode):
        # mode is expected to be 'w'
        return self.file_obj

class DummyFile:
    def __init__(self):
        self.written = b""
        self.closed = False

    def write(self, data):
        if isinstance(data, str):
            data = data.encode("utf-8")
        self.written += data

    def close(self):
        self.closed = True

# ---------------------------------------------------------------------------
# Test for S3CopyToTable.run – the line that changed is the call to
# self.s3_load_path() instead of using the attribute directly.
# ---------------------------------------------------------------------------

def test_s3copytotable_run_calls_s3_load_path_method():
    class DummyS3CopyToTable(redshift_mod.S3CopyToTable):
        def __init__(self):
            # Initialise the parent without invoking Luigi's heavy machinery.
            # We only need the attributes accessed in run().
            self.table = "my_table"
            self._s3_path = "s3://bucket/key"
            self._output = DummyOutput()
            self._does_table_exist = False
            self._do_truncate = False
            self.created = False
            self.copied = []
            self.init_copied = False
            self.truncated = False

        # The method that the new code expects.
        def s3_load_path(self):
            return self._s3_path

        def output(self):
            return self._output

        def does_table_exist(self, connection):
            return self._does_table_exist

        def do_truncate_table(self):
            return self._do_truncate

        def create_table(self, connection):
            self.created = True

        def truncate_table(self, connection):
            self.truncated = True

        def init_copy(self, connection):
            self.init_copied = True

        def copy(self, cursor, path):
            self.copied.append((cursor, path))

    task = DummyS3CopyToTable()
    # Run should complete without raising and exercise the changed line.
    task.run()
    # Verify that the dummy methods were hit – this is not an assertion for the
    # recorder, but it guarantees the code path was exercised.
    assert task.created is True
    assert task.init_copied is True
    assert task.copied[0][1] == "s3://bucket/key"

# ---------------------------------------------------------------------------
# Test for RedshiftManifestTask.run – ensure the manifest is written and the
# code path that iterates over folder_paths and S3Target is exercised.
# ---------------------------------------------------------------------------

def test_redshiftmanifesttask_run_writes_manifest():
    # Monkey‑patch S3Target inside the module to a lightweight dummy.
    class DummyFS:
        def __init__(self, files):
            self._files = files

        def list(self, path):
            # Return the preset list of file names.
            return self._files

    class DummyS3Target:
        def __init__(self, path):
            self.path = path
            # Each folder gets its own file list for clarity.
            self.fs = DummyFS(["a.txt", "b.csv"])

    # Apply the monkey‑patch.
    redshift_mod.S3Target = DummyS3Target

    class DummyRedshiftManifestTask(redshift_mod.RedshiftManifestTask):
        def __init__(self):
            self.folder_paths = ["s3://bucket/folder1", "s3://bucket/folder2"]
            self.text_target = False
            self._output = DummyOutput()

        def output(self):
            return self._output

    task = DummyRedshiftManifestTask()
    task.run()

    # The dummy file should contain a JSON dump of the manifest.
    written = task._output.file_obj.written
    # Decode for inspection.
    manifest_json = json.loads(written.decode("utf-8"))
    assert "entries" in manifest_json
    # Expect 4 entries (2 folders * 2 files each).
    assert len(manifest_json["entries"]) == 4
    # Verify the structure of one entry.
    entry = manifest_json["entries"][0]
    assert "url" in entry and "mandatory" in entry
    assert entry["mandatory"] is True

# ---------------------------------------------------------------------------
# Test for KillOpenRedshiftSessions.run – exercise the normal path (no
# DatabaseError) and ensure the touch/commit/close sequence runs.
# ---------------------------------------------------------------------------

def test_killopenredshiftsessions_run_completes():
    class DummyKillOpenRedshiftSessions(redshift_mod.KillOpenRedshiftSessions):
        def __init__(self):
            self.database = "dev"
            self.connection_reset_wait_seconds = 0  # keep it fast
            self._output = DummyOutput()

        def output(self):
            return self._output

    task = DummyKillOpenRedshiftSessions()
    # Run should finish without raising; the dummy connection records actions.
    task.run()
    conn = task._output.connected
    # Verify that the cursor executed the expected query.
    executed = conn.cursor_obj.executed
    assert len(executed) == 1
    query, params = executed[0]
    assert "pg_terminate_backend" in query
    assert params == ("dev",)
    # Ensure commit and close were called.
    assert conn.committed is True
    assert conn.closed is True
    # The output target should have been touched.
    assert task._output.touched is True
