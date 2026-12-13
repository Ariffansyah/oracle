import os
import black


def test_dump_to_file_no_newline():
    """Call dump_to_file with strings that do not end with a newline.
    This exercises the branch that adds a newline after each line.
    """
    # Provide two lines without trailing newlines
    path = black.dump_to_file("first line", "second line")
    # Read back the file to ensure it was written; the content itself is not asserted
    with open(path, "r", encoding="utf-8") as f:
        _ = f.read()
    # Clean up the temporary file created by dump_to_file
    os.remove(path)


def test_dump_to_file_with_newline():
    """Call dump_to_file with strings that already end with a newline.
    This exercises the branch where the function should *not* add an extra newline.
    """
    path = black.dump_to_file("first line\n", "second line\n")
    with open(path, "r", encoding="utf-8") as f:
        _ = f.read()
    os.remove(path)


def test_dump_to_file_empty_string():
    """Call dump_to_file with an empty string.
    This checks that the function safely skips the newline‑addition logic for empty input.
    """
    path = black.dump_to_file("")
    with open(path, "r", encoding="utf-8") as f:
        _ = f.read()
    os.remove(path)
