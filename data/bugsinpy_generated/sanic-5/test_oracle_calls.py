import logging
import copy
import pytest

# Import the module that contains the changed LOGGING_CONFIG_DEFAULTS
import sanic.log as sanic_log


def test_logging_config_contains_root_key():
    """Ensure that the default logging configuration now uses the "root" key.

    The commit changed the key from "sanic.root" to "root". This test accesses the
    LOGGING_CONFIG_DEFAULTS constant directly and verifies the presence of the new
    key while the old key is absent.
    """
    config = sanic_log.LOGGING_CONFIG_DEFAULTS
    # The new key should be present
    assert "root" in config.get("loggers", {}), "'root' logger key missing"
    # The old key should no longer be present
    assert "sanic.root" not in config.get("loggers", {}), "'sanic.root' logger key still present"


def test_setup_logging_uses_updated_config():
    """Run the setup_logging function with a copy of the default config.

    This exercises the code path that consumes LOGGING_CONFIG_DEFAULTS, ensuring
    that the change to the logger name does not raise any exceptions and that a
    logger with the expected name can be retrieved afterwards.
    """
    # Make a deep copy so that we do not mutate the module-level constant.
    config_copy = copy.deepcopy(sanic_log.LOGGING_CONFIG_DEFAULTS)

    # The setup_logging function may not exist in older versions; guard against
    # AttributeError so the test suite continues even if the function is absent.
    if not hasattr(sanic_log, "setup_logging"):
        pytest.skip("sanic.log.setup_logging is not defined in this version")

    # Call the function – any exception will be recorded by the test harness.
    sanic_log.setup_logging(config_copy)

    # After configuration, the logger named "root" should be obtainable.
    logger = logging.getLogger("root")
    # Verify that the logger's level matches the default defined in the config.
    expected_level = config_copy["loggers"]["root"]["level"]
    # Convert the textual level to the numeric constant used by the logging module.
    numeric_level = getattr(logging, expected_level)
    assert logger.level == numeric_level
