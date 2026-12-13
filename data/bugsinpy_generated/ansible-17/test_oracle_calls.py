import importlib
import types
import re
import time

import pytest

# Import the module under test
linux_mod = importlib.import_module('lib.ansible.module_utils.facts.hardware.linux')
LinuxHardware = linux_mod.LinuxHardware

# Helper classes to replace ThreadPool and its async result
class FakeAsyncResult:
    def __init__(self, ready=True, successful=True, result=None, exception_msg=None):
        self._ready = ready
        self._successful = successful
        self._result = result
        self._exception_msg = exception_msg

    def ready(self):
        return self._ready

    def successful(self):
        return self._successful

    def get(self):
        if self._successful:
            return self._result
        # mimic the behaviour of AsyncResult.get() when not successful
        return self._exception_msg

class FakeThreadPool:
    def __init__(self, processes=None):
        self.processes = processes
        self.closed = False

    def apply_async(self, func, args=()):
        # The test will set the attribute ``_fake_async_result`` on the instance
        # to control what is returned.
        return getattr(self, '_fake_async_result')

    def close(self):
        self.closed = True

# Dummy AnsibleModule replacement
class DummyModule:
    def __init__(self):
        self.warn_messages = []
        self.run_command_environ_update = {}

    def warn(self, msg):
        self.warn_messages.append(msg)

# Utility to build a LinuxHardware instance with injected behaviours
def build_hw(mtab_entries, bind_mounts=None, uuids=None, async_result=None):
    bind_mounts = bind_mounts or []
    uuids = uuids or {}
    hw = LinuxHardware()
    hw.module = DummyModule()
    # Monkey‑patch the data‑source methods
    hw._find_bind_mounts = lambda: bind_mounts
    hw._lsblk_uuid = lambda: uuids
    hw._mtab_entries = lambda: mtab_entries
    # Replace get_mount_info with a dummy (won't be called directly because we mock async)
    hw.get_mount_info = lambda mount, device, uuids: ({}, None)
    # Patch the ThreadPool used inside get_mount_facts
    linux_mod.ThreadPool = FakeThreadPool
    # Attach the async result that the fake pool will return
    FakeThreadPool._fake_async_result = async_result or FakeAsyncResult()
    return hw

# ---------------------------------------------------------------------------
# Test 1: bind mount where options do NOT already contain a bind marker –
# the code should append ",bind" to the options string.
def test_bind_mount_adds_bind_option():
    mtab = [["/dev/sda1", "/data", "ext4", "rw"]]
    hw = build_hw(mtab_entries=mtab, bind_mounts=["/data"],
                  async_result=FakeAsyncResult(result=({}, "UUID-1")))
    result = hw.get_mount_facts()
    assert len(result["mounts"]) == 1
    mount_info = result["mounts"][0]
    # The original options were "rw"; after processing they should become "rw,bind"
    assert mount_info["options"] == "rw,bind"
    assert mount_info["uuid"] == "UUID-1"

# ---------------------------------------------------------------------------
# Test 2: bind mount where options already match the MTAB_BIND_MOUNT_RE regex –
# the code must NOT add another ",bind".
def test_bind_mount_already_marked():
    # The regex r'.*bind.*"' matches any string containing "bind" followed later by a double quote.
    options = 'rw,bind,"'
    mtab = [["/dev/sda2", "/backup", "ext4", options]]
    hw = build_hw(mtab_entries=mtab, bind_mounts=["/backup"],
                  async_result=FakeAsyncResult(result=({}, "UUID-2")))
    result = hw.get_mount_facts()
    assert len(result["mounts"]) == 1
    mount_info = result["mounts"][0]
    # Options should be unchanged because they already match the regex.
    assert mount_info["options"] == options
    assert mount_info["uuid"] == "UUID-2"

# ---------------------------------------------------------------------------
# Test 3: entry where device does not start with '/' and does not contain ':/' –
# the entry should be skipped entirely.
def test_non_path_device_is_skipped():
    mtab = [["tmpfs", "/tmp", "tmpfs", "rw"]]
    hw = build_hw(mtab_entries=mtab, async_result=FakeAsyncResult())
    result = hw.get_mount_facts()
    # No mounts should be reported because the entry is filtered out.
    assert result["mounts"] == []

# ---------------------------------------------------------------------------
# Test 4: entry with fstype "none" – should also be skipped.
def test_fstype_none_is_skipped():
    mtab = [["/dev/loop0", "/mnt/loop", "none", "rw"]]
    hw = build_hw(mtab_entries=mtab, async_result=FakeAsyncResult())
    result = hw.get_mount_facts()
    assert result["mounts"] == []

# ---------------------------------------------------------------------------
# Test 5: successful async result returns size information and uuid.
def test_successful_async_result_merges_data():
    size_info = {"size_total": 1024, "size_used": 512}
    async_res = FakeAsyncResult(result=(size_info, "UUID-5"))
    mtab = [["/dev/sdb1", "/var", "ext4", "rw"]]
    hw = build_hw(mtab_entries=mtab, async_result=async_res)
    result = hw.get_mount_facts()
    assert len(result["mounts"]) == 1
    mount_info = result["mounts"][0]
    assert mount_info["size_total"] == 1024
    assert mount_info["size_used"] == 512
    assert mount_info["uuid"] == "UUID-5"

# ---------------------------------------------------------------------------
# Test 6: async result reports failure – a warning should be recorded and a note added.
def test_async_failure_records_warning_and_note():
    async_res = FakeAsyncResult(successful=False, exception_msg="boom")
    mtab = [["/dev/sdc1", "/opt", "ext4", "rw"]]
    hw = build_hw(mtab_entries=mtab, async_result=async_res)
    result = hw.get_mount_facts()
    assert len(result["mounts"]) == 1
    mount_info = result["mounts"][0]
    # The warning should have been emitted via the dummy module.
    assert any("Error prevented getting extra info for mount /opt" in w for w in hw.module.warn_messages)
    # The mount info should contain a note about the failure.
    assert "note" in mount_info
    assert "Could not get extra information" in mount_info["note"]

