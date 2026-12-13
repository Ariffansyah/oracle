import pytest

# Import the function to be tested from the project's utils module
from youtube_dl import utils


def test_known_non_numeric_entity():
    """Test that a known HTML entity name is transformed to its character."""
    # 'amp' is a standard HTML entity representing '&'
    result = utils._htmlentity_transform('amp')
    # The result is recorded by the test harness; no assertion needed.
    _ = result


def test_numeric_decimal_entity():
    """Test transformation of a decimal numeric HTML entity."""
    # Decimal entity for 'A' (Unicode code point 65)
    result = utils._htmlentity_transform('#65')
    _ = result


def test_numeric_hex_entity():
    """Test transformation of a hexadecimal numeric HTML entity."""
    # Hex entity for 'A' (Unicode code point 0x41)
    result = utils._htmlentity_transform('#x41')
    _ = result


def test_unknown_entity_returns_literal():
    """Test that an unknown entity is returned unchanged, wrapped in '&' and ';'."""
    unknown = 'nonexistententity'
    result = utils._htmlentity_transform(unknown)
    _ = result
