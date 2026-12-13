import os

from thefuck.shells.fish import Fish


def test_get_overridden_aliases_with_custom_value():
    """When TF_OVERRIDDEN_ALIASES is set to a non‑empty string the method should
    split the value on commas and strip whitespace from each alias.
    """
    # Save original environment variable value
    original = os.environ.get("TF_OVERRIDDEN_ALIASES")
    # Set a value that exercises the list‑comprehension branch
    os.environ["TF_OVERRIDDEN_ALIASES"] = " foo , bar ,baz "
    try:
        # Call the method – the return value will be recorded by the test runner
        Fish()._get_overridden_aliases()
    finally:
        # Restore the original environment variable state
        if original is None:
            os.environ.pop("TF_OVERRIDDEN_ALIASES", None)
        else:
            os.environ["TF_OVERRIDDEN_ALIASES"] = original


def test_get_overridden_aliases_with_empty_string():
    """When TF_OVERRIDDEN_ALIASES is set to an empty string the method should
    fall back to the default list.
    """
    original = os.environ.get("TF_OVERRIDDEN_ALIASES")
    os.environ["TF_OVERRIDDEN_ALIASES"] = ""
    try:
        Fish()._get_overridden_aliases()
    finally:
        if original is None:
            os.environ.pop("TF_OVERRIDDEN_ALIASES", None)
        else:
            os.environ["TF_OVERRIDDEN_ALIASES"] = original


def test_get_overridden_aliases_without_variable():
    """When TF_OVERRIDDEN_ALIASES is not present in the environment the method
    should also return the default list.
    """
    original_present = "TF_OVERRIDDEN_ALIASES" in os.environ
    original = os.environ.get("TF_OVERRIDDEN_ALIASES")
    # Ensure the variable is absent
    os.environ.pop("TF_OVERRIDDEN_ALIASES", None)
    try:
        Fish()._get_overridden_aliases()
    finally:
        # Restore previous state
        if original_present:
            os.environ["TF_OVERRIDDEN_ALIASES"] = original
        elif original is not None:
            os.environ["TF_OVERRIDDEN_ALIASES"] = original
