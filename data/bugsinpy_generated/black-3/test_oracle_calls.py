import os
import tempfile
from click.testing import CliRunner

# Import the CLI entry point from the black project. The command function is
# named ``black`` and is defined in ``black.py``.
from black import black as cli


def test_config_option_with_existing_file():
    """Pass a path that exists to the ``--config`` option.

    The original code required the file to exist (``exists=True``). The
    updated code relaxes this requirement, but an existing file should still be
    accepted. This call records the arguments and any exception raised.
    """
    runner = CliRunner()
    # Create a temporary file that will be automatically deleted when closed.
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        existing_path = tmp.name
    # Invoke the CLI with the ``--config`` option pointing to the existing file.
    result = runner.invoke(cli, ["--config", existing_path])
    # Clean up the temporary file.
    try:
        os.remove(existing_path)
    except OSError:
        pass
    # No assertions – the test harness records the call details.
    _ = result  # silence unused variable warning


def test_config_option_with_nonexistent_file():
    """Pass a path that does **not** exist to the ``--config`` option.

    Before the commit this would raise a validation error because ``exists``
    was ``True``. After the change the CLI should accept the path and proceed
    (or raise a different error downstream). The test simply records the
    invocation.
    """
    runner = CliRunner()
    # Choose a filename that is very unlikely to exist.
    nonexistent_path = os.path.join(tempfile.gettempdir(), "black_config_nonexistent_12345.toml")
    # Ensure the file truly does not exist.
    if os.path.exists(nonexistent_path):
        try:
            os.remove(nonexistent_path)
        except OSError:
            pass
    # Invoke the CLI with the ``--config`` option pointing to the nonexistent file.
    result = runner.invoke(cli, ["--config", nonexistent_path])
    # No cleanup needed for a non‑existent file.
    _ = result  # silence unused variable warning
