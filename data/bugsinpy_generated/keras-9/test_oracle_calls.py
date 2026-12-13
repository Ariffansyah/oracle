import pytest
from docs import autogen

def test_process_list_block_with_double_newline():
    # Docstring contains a double newline after the list block.
    docstring = (
        "    item1: value1\n"
        "    item2: value2\n"
        "\n"
        "\n"
        "Additional text after the block."
    )
    starting_point = 0
    section_end = len(docstring)
    leading_spaces = 4  # the list lines are indented by 4 spaces
    marker = "<MARKER>"
    # Call the function; any exception will cause the test to fail.
    result_docstring, result_block = autogen.process_list_block(
        docstring, starting_point, section_end, leading_spaces, marker
    )
    # No assertions needed; the test records the call.
    assert isinstance(result_docstring, str)
    assert isinstance(result_block, str)

def test_process_list_block_without_double_newline():
    # Docstring does NOT contain a double newline after the starting point.
    docstring = (
        "    itemA: alpha\n"
        "    itemB: beta"
    )
    starting_point = 0
    section_end = len(docstring)
    leading_spaces = 4
    marker = "<MARKER>"
    result_docstring, result_block = autogen.process_list_block(
        docstring, starting_point, section_end, leading_spaces, marker
    )
    assert isinstance(result_docstring, str)
    assert isinstance(result_block, str)
