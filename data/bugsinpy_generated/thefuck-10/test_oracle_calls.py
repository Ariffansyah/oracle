import pytest
from types import SimpleNamespace

from thefuck.rules.man import get_new_command


def make_command(script: str, stderr: str = ""):
    """Create a minimal command object mimicking thefuck.types.Command.
    The real Command splits the script on whitespace for script_parts.
    """
    return SimpleNamespace(
        script=script,
        script_parts=script.split(),
        stderr=stderr,
    )


def test_get_new_command_swaps_3_to_2():
    # Script contains a '3' that should be replaced with '2'.
    cmd = make_command("git checkout 3branch")
    result = get_new_command(cmd)
    # The function returns the replaced string directly.
    assert result == "git checkout 2branch"


def test_get_new_command_swaps_2_to_3():
    # Script contains a '2' but no '3'; it should be replaced with '3'.
    cmd = make_command("git checkout 2branch")
    result = get_new_command(cmd)
    assert result == "git checkout 3branch"


def test_get_new_command_builds_help_and_section_variants():
    # Script without '2' or '3' goes through the list-building logic.
    cmd = make_command("man ls")
    result = get_new_command(cmd)

    # Expected values based on the implementation.
    last_arg_help = "ls --help"
    section_3 = "man 3 ls"
    section_2 = "man 2 ls"

    assert isinstance(result, list)
    assert result[0] == last_arg_help
    assert result[1] == section_3
    assert result[2] == section_2
