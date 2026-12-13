import sys
from thefuck.types import Command
from thefuck.rules import git_branch_exists

def test_match_branch_present_and_fatal():
    cmd = Command(
        script='git branch',
        stdout='',
        stderr="fatal: A branch named 'feature' already exists.",
        return_code=1,
    )
    git_branch_exists.match(cmd)

def test_match_branch_missing_in_script():
    cmd = Command(
        script='git checkout master',
        stdout='',
        stderr="fatal: A branch named 'feature' already exists.",
        return_code=1,
    )
    git_branch_exists.match(cmd)

def test_match_fatal_missing():
    cmd = Command(
        script='git branch',
        stdout='',
        stderr='some other error',
        return_code=1,
    )
    git_branch_exists.match(cmd)

def test_get_new_command():
    cmd = Command(
        script='git branch',
        stdout='',
        stderr="fatal: A branch named 'feature' already exists.",
        return_code=1,
    )
    # Exhaust the generator to trigger all yields
    list(git_branch_exists.get_new_command(cmd))
