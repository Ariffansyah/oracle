import os
import sys
import tempfile
import contextlib
import io
import logging
from cookiecutter import generate as gen
from cookiecutter import hooks as hk

# Helper context manager that does nothing
@contextlib.contextmanager
def dummy_cm(*args, **kwargs):
    yield

# ---------------------------------------------------------------------------
# generate_files tests – focus on the pre‑generation hook handling which was
# changed in the commit.
# ---------------------------------------------------------------------------

def test_generate_files_pre_hook_failure():
    """When the pre‑gen hook returns a non‑zero status, generate_files should
    abort and return ``None``.
    """
    # Setup a temporary directory to act as the repository/template root.
    with tempfile.TemporaryDirectory() as repo_dir:
        # Patch the helpers used inside generate_files so that no real file
        # operations are performed.
        gen.work_in = dummy_cm
        gen.find_template = lambda rd: rd  # template_dir == repo_dir
        gen.render_and_create_dir = lambda unrendered_dir, ctx, out_dir, ow: os.path.join(out_dir, "proj")
        gen.copy_without_render = lambda path, ctx: False
        gen.generate_file = lambda project_dir, infile, ctx, env: None
        # Force the pre‑gen hook to return a failure code (e.g. 1).
        gen.run_hook = lambda name, project_dir, ctx: 1
        # The function should return ``None`` because it aborts early.
        result = gen.generate_files(repo_dir)
        assert result is None


def test_generate_files_pre_hook_success():
    """When the pre‑gen hook returns ``EXIT_SUCCESS`` the generation proceeds
    and the function returns the project directory path.
    """
    with tempfile.TemporaryDirectory() as repo_dir:
        gen.work_in = dummy_cm
        gen.find_template = lambda rd: rd
        gen.render_and_create_dir = lambda unrendered_dir, ctx, out_dir, ow: os.path.join(out_dir, "proj")
        gen.copy_without_render = lambda path, ctx: False
        gen.generate_file = lambda project_dir, infile, ctx, env: None
        # Return the constant defined in ``cookiecutter.hooks``.
        gen.run_hook = lambda name, project_dir, ctx: hk.EXIT_SUCCESS
        result = gen.generate_files(repo_dir)
        # The returned path should be the absolute path of the fake project dir.
        assert isinstance(result, str)
        assert os.path.isabs(result)
        # It should end with the directory name we forced in the stub.
        assert result.endswith(os.path.join(os.path.abspath(repo_dir), "proj"))

# ---------------------------------------------------------------------------
# hooks.run_script tests – verify that the exit status of a script is returned.
# ---------------------------------------------------------------------------

def test_run_script_python_exit():
    """A ``.py`` script should be executed with the current interpreter and its
    exit status returned.
    """
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False) as tf:
        tf.write(b"import sys; sys.exit(42)")
        script_path = tf.name
    try:
        status = hk.run_script(script_path)
        assert status == 42
    finally:
        os.remove(script_path)

# ---------------------------------------------------------------------------
# hooks.run_script_with_context tests – ensure Jinja rendering and execution.
# ---------------------------------------------------------------------------

def test_run_script_with_context():
    """The script template should be rendered with the provided context before
    execution and the resulting exit code returned.
    """
    # Template that exits with the value supplied in the context.
    script_content = "import sys; sys.exit({{ code }})"
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as tf:
        tf.write(script_content)
        template_path = tf.name
    try:
        status = hk.run_script_with_context(template_path, cwd=".", context={"code": 0})
        assert status == 0
    finally:
        os.remove(template_path)

# ---------------------------------------------------------------------------
# hooks.run_hook tests – both the "no hook" and "hook present" branches.
# ---------------------------------------------------------------------------

def test_run_hook_no_script():
    """When no hook script is found, ``run_hook`` should return ``EXIT_SUCCESS``.
    """
    # Ensure ``find_hooks`` reports an empty mapping.
    hk.find_hooks = lambda: {}
    status = hk.run_hook("nonexistent", project_dir=".", context={})
    assert status == hk.EXIT_SUCCESS


def test_run_hook_with_script():
    """When a hook script exists, it should be rendered (if needed) and executed,
    returning the script's exit status.
    """
    # Create a simple hook script that exits with 7.
    script_body = "import sys; sys.exit(7)"
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode="w", encoding="utf-8") as tf:
        tf.write(script_body)
        hook_path = tf.name
    try:
        # Mock ``find_hooks`` to return our script for the requested hook name.
        hk.find_hooks = lambda: {"pre_gen_project": hook_path}
        status = hk.run_hook("pre_gen_project", project_dir=".", context={})
        assert status == 7
    finally:
        os.remove(hook_path)
