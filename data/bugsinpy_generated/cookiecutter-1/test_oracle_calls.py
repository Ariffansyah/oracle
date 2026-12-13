import os
import json
import tempfile
from cookiecutter.generate import generate_context
from cookiecutter.exceptions import ContextDecodingException


def test_generate_context_reads_valid_json():
    # Create a temporary JSON file with a known name to test filename stem handling
    with tempfile.NamedTemporaryFile(delete=False, suffix=".json", prefix="mytemplate_") as tmp:
        tmp_path = tmp.name
        # Write simple JSON content
        json.dump({"key": "value"}, tmp)
    # Ensure the file is closed before generate_context opens it
    try:
        # Call the function; this will exercise the `open(context_file)` line
        result = generate_context(context_file=tmp_path)
        # Access the result to guarantee the call was executed
        _ = result
    finally:
        os.remove(tmp_path)


def test_generate_context_raises_on_invalid_json():
    # Create a temporary file containing malformed JSON
    with tempfile.NamedTemporaryFile(delete=False, suffix=".json", prefix="badtemplate_") as tmp:
        tmp_path = tmp.name
        tmp.write(b"{ invalid json }")
    try:
        # The function should raise ContextDecodingException due to JSON decode error
        try:
            generate_context(context_file=tmp_path)
        except ContextDecodingException as exc:
            # Capture the exception to ensure the branch was taken
            _ = exc
        else:
            # If no exception is raised, re‑raise to make the test fail (pytest will report it)
            raise AssertionError("ContextDecodingException was not raised for malformed JSON")
    finally:
        os.remove(tmp_path)
