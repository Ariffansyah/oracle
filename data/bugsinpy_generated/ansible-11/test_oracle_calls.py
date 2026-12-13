import re

# Import the module under test
from lib.ansible.modules.network.ios import ios_banner

# Simple dummy module object mimicking AnsibleModule's params attribute
class DummyModule:
    def __init__(self, params):
        self.params = params

# ---------------------------------------------------------------------------
# map_obj_to_commands – absent state, banner should be removed
def test_map_obj_to_commands_absent():
    module = DummyModule({"banner": "login", "state": "absent"})
    # have contains a non‑empty text, want is empty (no change needed)
    updates = ({}, {"text": "existing banner"})
    # Call the function – the result will be recorded by the test harness
    ios_banner.map_obj_to_commands(updates, module)

# map_obj_to_commands – present state, new text differs, strip should be applied
def test_map_obj_to_commands_present_new_text():
    module = DummyModule({"banner": "motd", "state": "present"})
    # want has leading/trailing whitespace and a newline that should be stripped
    want = {"text": "  Hello World \n"}
    have = {"text": "Old banner"}
    updates = (want, have)
    ios_banner.map_obj_to_commands(updates, module)

# map_obj_to_commands – present state, text unchanged, no command generated
def test_map_obj_to_commands_present_no_change():
    module = DummyModule({"banner": "motd", "state": "present"})
    want = {"text": "Same banner"}
    have = {"text": "Same banner"}
    updates = (want, have)
    ios_banner.map_obj_to_commands(updates, module)

# ---------------------------------------------------------------------------
# map_config_to_obj – first exec_command succeeds (rc == 0)
def test_map_config_to_obj_rc_zero():
    # Stub exec_command to return rc == 0 for the first call
    def fake_exec_command(module, cmd):
        return (0, "Current banner text", "")
    ios_banner.exec_command = fake_exec_command
    module = DummyModule({"banner": "login"})
    ios_banner.map_config_to_obj(module)

# map_config_to_obj – first exec_command fails, second succeeds with regex extraction
def test_map_config_to_obj_regex_extraction():
    # Stateful stub: first call returns failure, second returns a config containing ^C delimiters
    call_counter = {"count": 0}
    def fake_exec_command(module, cmd):
        if call_counter["count"] == 0:
            call_counter["count"] += 1
            return (1, "", "error")  # first command fails
        else:
            # second command returns a banner block with ^C delimiters
            return (1, "banner login ^CExtracted Text^C", "")
    ios_banner.exec_command = fake_exec_command
    module = DummyModule({"banner": "login"})
    ios_banner.map_config_to_obj(module)

# map_config_to_obj – both commands fail, resulting in absent state
def test_map_config_to_obj_no_banner():
    def fake_exec_command(module, cmd):
        return (1, "", "error")
    ios_banner.exec_command = fake_exec_command
    module = DummyModule({"banner": "login"})
    ios_banner.map_config_to_obj(module)

# ---------------------------------------------------------------------------
# map_params_to_obj – text is stripped when present
def test_map_params_to_obj_stripping():
    module = DummyModule({"banner": "login", "text": "  Some text with spaces \n", "state": "present"})
    ios_banner.map_params_to_obj(module)

# map_params_to_obj – text is None (no stripping performed)
def test_map_params_to_obj_none_text():
    module = DummyModule({"banner": "login", "text": None, "state": "absent"})
    ios_banner.map_params_to_obj(module)
