import os
from thefuck.rules import fix_file

class DummyCommand:
    def __init__(self, stderr):
        self.stderr = stderr

def test_match_editor_not_set():
    # Ensure EDITOR is not present in the environment.
    had_editor = 'EDITOR' in os.environ
    old_value = os.environ.get('EDITOR')
    if had_editor:
        del os.environ['EDITOR']
    # Monkey‑patch _search to return a truthy object.
    original_search = fix_file._search
    fix_file._search = lambda stderr: object()
    try:
        cmd = DummyCommand(stderr='some error output')
        result = fix_file.match(cmd, None)
    finally:
        # Restore patched function and environment.
        fix_file._search = original_search
        if had_editor:
            os.environ['EDITOR'] = old_value

def test_match_editor_set_no_search_match():
    # Ensure EDITOR is set.
    had_editor = 'EDITOR' in os.environ
    old_value = os.environ.get('EDITOR')
    os.environ['EDITOR'] = 'vim'
    # Monkey‑patch _search to return None (no match).
    original_search = fix_file._search
    fix_file._search = lambda stderr: None
    try:
        cmd = DummyCommand(stderr='different error')
        result = fix_file.match(cmd, None)
    finally:
        fix_file._search = original_search
        if had_editor:
            os.environ['EDITOR'] = old_value
        else:
            del os.environ['EDITOR']

def test_match_editor_set_with_search_match():
    # Ensure EDITOR is set.
    had_editor = 'EDITOR' in os.environ
    old_value = os.environ.get('EDITOR')
    os.environ['EDITOR'] = 'nano'
    # Prepare a distinct object to be returned by _search.
    sentinel = object()
    original_search = fix_file._search
    fix_file._search = lambda stderr: sentinel
    try:
        cmd = DummyCommand(stderr='error containing file path')
        result = fix_file.match(cmd, None)
    finally:
        fix_file._search = original_search
        if had_editor:
            os.environ['EDITOR'] = old_value
        else:
            del os.environ['EDITOR']
