import pytest

from thefuck.rules.open import get_new_command
from thefuck.types import Command


def test_get_new_command_standard():
    cmd = Command(script='open example.com', stdout='', stderr='', return_code=0)
    # Execute the changed line; the test harness records arguments and return value.
    get_new_command(cmd, {})


def test_get_new_command_no_rest():
    cmd = Command(script='open ', stdout='', stderr='', return_code=0)
    get_new_command(cmd, {})


def test_get_new_command_no_prefix():
    cmd = Command(script='something else', stdout='', stderr='', return_code=0)
    get_new_command(cmd, {})
