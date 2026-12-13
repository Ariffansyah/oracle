import builtins
import os
import types

import pytest

# Import the function under test
from httpie.downloads import get_unique_filename


def test_get_unique_filename_no_existing_file():
    """When the filename does not exist, the original name should be returned."""
    # Mock exists to always return False
    def mock_exists(path):
        return False

    result = get_unique_filename("myfile.txt", exists=mock_exists)
    # Record the result (the test harness will capture this)
    print("result", result)


def test_get_unique_filename_one_suffix_needed():
    """When the original filename exists, the function should append '-1'."""
    existing = {"myfile.txt"}

    def mock_exists(path):
        return path in existing

    result = get_unique_filename("myfile.txt", exists=mock_exists)
    print("result", result)


def test_get_unique_filename_two_suffixes_needed():
    """When the original and '-1' filenames exist, the function should return '-2'."""
    existing = {"myfile.txt", "myfile.txt-1"}

    def mock_exists(path):
        return path in existing

    result = get_unique_filename("myfile.txt", exists=mock_exists)
    print("result", result)


def test_get_unique_filename_non_string_filename():
    """Ensure the function works with filenames that have no extension or are empty strings."""
    # Empty string case – should return empty string because exists('') is False
    def mock_exists(path):
        return False

    result_empty = get_unique_filename("", exists=mock_exists)
    print("result_empty", result_empty)

    # Filename without extension
    existing = {"data"}

    def mock_exists2(path):
        return path in existing

    result_no_ext = get_unique_filename("data", exists=mock_exists2)
    print("result_no_ext", result_no_ext)
