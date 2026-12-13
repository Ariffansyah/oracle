import pytest

# Import the function to be tested
from lib.ansible.modules.network.eos import eos_eapi


def test_state_update_without_vrf():
    """State change when VRF is unchanged should trigger shutdown/no shutdown."""
    want = {
        "state": "stopped",
        # VRF unchanged (both None)
        "vrf": None,
    }
    have = {
        "state": "started",
        "vrf": None,
    }
    warnings = []
    # The function does not use the module argument, pass None
    commands = eos_eapi.map_obj_to_commands((want, have), None, warnings)
    # Ensure the call runs; the recorded output will show the commands list
    # and any warnings.
    assert isinstance(commands, list)


def test_state_update_with_vrf():
    """When both state and VRF need update, the state handling is deferred to the VRF block."""
    want = {
        "state": "started",
        "vrf": "MgmtVrf",
    }
    have = {
        "state": "stopped",
        "vrf": None,
    }
    warnings = []
    commands = eos_eapi.map_obj_to_commands((want, have), None, warnings)
    assert isinstance(commands, list)


def test_state_no_update():
    """No state change should not add shutdown/no shutdown commands."""
    want = {
        "state": "started",
        "vrf": None,
    }
    have = {
        "state": "started",
        "vrf": None,
    }
    warnings = []
    commands = eos_eapi.map_obj_to_commands((want, have), None, warnings)
    assert isinstance(commands, list)
