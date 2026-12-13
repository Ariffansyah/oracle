import os
import tempfile
import types
import builtins
import importlib
import pytest

# Import the module under test
hooks = importlib.import_module('cookiecutter.hooks')

# Helper to temporarily replace an attribute on the hooks module
class _patch:
    def __init__(self, target, name, new):
        self.target = target
        self.name = name
        self.new = new
        self.original = getattr(target, name)
    def __enter__(self):
        setattr(self.target, self.name, self.new)
        return self
    def __exit__(self, exc_type, exc, tb):
        setattr(self.target, self.name, self.original)
        return False

def test_find_hook_returns_none_when_dir_missing():
    """When the hooks directory does not exist, find_hook should return None."""
    # Use a path that is very unlikely to exist
    non_existent_dir = os.path.join(tempfile.gettempdir(), 'definitely_not_a_dir_12345')
    # Ensure it really does not exist
    if os.path.isdir(non_existent_dir):
        pytest.skip('Test environment already contains the directory, cannot guarantee missing')
    result = hooks.find_hook('any_hook', hooks_dir=non_existent_dir)
    assert result is None

def test_find_hook_returns_none_when_no_valid_hook(tmp_path):
    """When the directory exists but contains no file that matches the hook name,
    find_hook should return None.
    """
    # Create an empty temporary directory to act as hooks_dir
    hooks_dir = tmp_path / 'hooks'
    hooks_dir.mkdir()
    # Create a file that should *not* be considered a valid hook
    (hooks_dir / 'unrelated.txt').write_text('nothing')

    # Monkey‑patch valid_hook so that it only accepts files named exactly
    # "myhook.py" (the hook name we will query).
    def fake_valid_hook(filename, hook_name):
        return filename == f"{hook_name}.py"

    with _patch(hooks, 'valid_hook', fake_valid_hook):
        result = hooks.find_hook('myhook', hooks_dir=str(hooks_dir))
    assert result is None

def test_find_hook_returns_absolute_path_when_valid_hook_present(tmp_path):
    """When a matching hook file exists, find_hook should return its absolute path."""
    hooks_dir = tmp_path / 'hooks'
    hooks_dir.mkdir()
    hook_name = 'pre_gen_project'
    hook_file = hooks_dir / f"{hook_name}.py"
    hook_file.write_text('# dummy hook script')

    # Same fake_valid_hook as above – only the exact name is accepted.
    def fake_valid_hook(filename, name):
        return filename == f"{name}.py"

    with _patch(hooks, 'valid_hook', fake_valid_hook):
        result = hooks.find_hook(hook_name, hooks_dir=str(hooks_dir))
    # The result should be the absolute path to the file we just created.
    assert result == os.path.abspath(str(hook_file))

def test_run_hook_does_nothing_when_no_script(monkeypatch):
    """If find_hook returns None, run_hook must not call run_script_with_context."""
    # Force find_hook to return None
    monkeypatch.setattr(hooks, 'find_hook', lambda hook_name: None)
    # Replace run_script_with_context with a spy that would raise if called
    def spy(*args, **kwargs):
        raise AssertionError('run_script_with_context should not be called')
    monkeypatch.setattr(hooks, 'run_script_with_context', spy)

    # Should simply return without error
    hooks.run_hook('any_hook', project_dir='.', context={})

def test_run_hook_executes_script_when_found(monkeypatch, tmp_path):
    """When find_hook finds a script, run_hook must invoke run_script_with_context
    with the correct arguments.
    """
    # Prepare a dummy script path
    dummy_script = tmp_path / 'dummy_hook.py'
    dummy_script.write_text('# dummy')
    dummy_path = os.path.abspath(str(dummy_script))

    # Mock find_hook to return our dummy script path
    monkeypatch.setattr(hooks, 'find_hook', lambda hook_name: dummy_path)

    # Capture the arguments passed to run_script_with_context
    captured = {}
    def fake_run_script_with_context(script, cwd, context):
        captured['script'] = script
        captured['cwd'] = cwd
        captured['context'] = context
    monkeypatch.setattr(hooks, 'run_script_with_context', fake_run_script_with_context)

    # Call run_hook with known parameters
    project_dir = '/some/project'
    context = {'key': 'value'}
    hooks.run_hook('dummy_hook', project_dir=project_dir, context=context)

    # Verify that the spy was called with the expected values
    assert captured.get('script') == dummy_path
    assert captured.get('cwd') == project_dir
    assert captured.get('context') == context
