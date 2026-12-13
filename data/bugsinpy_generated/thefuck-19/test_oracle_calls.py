import pytest

def test_git_push_force_get_new_command():
    from thefuck.rules.git_push_force import get_new_command
    class Cmd:
        def __init__(self, script):
            self.script = script
    # A typical git push command that should be transformed
    cmd = Cmd('git push origin master')
    # Execute the changed function; the result is recorded by the test harness
    new_command = get_new_command(cmd)
    # Access the variable so the call is not optimized away
    _ = new_command
