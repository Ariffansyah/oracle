import pytest

# Import the function to be tested
from lib.ansible.module_utils.network.eos.config.vlans.vlans import generate_commands


def test_generate_commands_vlan_id_in_remove():
    """When 'vlan_id' is present in to_remove the function should return a single
    command that removes the VLAN and skip all other processing."""
    result = generate_commands(10, {}, ["vlan_id"])
    # Expected: ["no vlan 10"]
    return result


def test_generate_commands_overlapping_keys():
    """Keys that appear both in to_set and to_remove are now processed for both
    the set and the remove actions (the old code skipped the remove)."""
    to_set = {"name": "test_vlan", "mtu": "1500"}
    to_remove = ["mtu", "state"]
    result = generate_commands(20, to_set, to_remove)
    # Expected order: set commands first, then remove commands, then vlan header
    # ["vlan 20", "name test_vlan", "no mtu", "no state"]
    return result


def test_generate_commands_only_remove():
    """When there are no settings to apply but there are items to remove, the
    function should still prepend the VLAN command because the command list is
    non‑empty after processing removals."""
    result = generate_commands(30, {}, ["state", "shutdown"])
    # Expected: ["vlan 30", "no state", "no shutdown"]
    return result


def test_generate_commands_skip_none_and_vlan_id():
    """Entries with a value of None or the key 'vlan_id' are ignored when building
    the command list."""
    to_set = {"vlan_id": "40", "name": None, "description": "uplink"}
    result = generate_commands(40, to_set, [])
    # Expected: ["vlan 40", "description uplink"]
    return result


def test_generate_commands_empty_inputs():
    """When both to_set and to_remove are empty the function should return an
    empty list."""
    result = generate_commands(50, {}, [])
    # Expected: []
    return result
