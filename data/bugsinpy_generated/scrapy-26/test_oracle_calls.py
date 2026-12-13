import pytest
import warnings
from scrapy.settings import BaseSettings

def test_getbool_true_string():
    settings = BaseSettings({"FLAG": "1"})
    assert settings.getbool("FLAG") is True

def test_getbool_true_int():
    settings = BaseSettings({"FLAG": 1})
    assert settings.getbool("FLAG") is True

def test_getbool_true_bool():
    settings = BaseSettings({"FLAG": True})
    assert settings.getbool("FLAG") is True

def test_getbool_false_string():
    settings = BaseSettings({"FLAG": "0"})
    assert settings.getbool("FLAG") is False

def test_getbool_false_int():
    settings = BaseSettings({"FLAG": 0})
    assert settings.getbool("FLAG") is False

def test_getbool_missing_with_default():
    settings = BaseSettings({})
    # default True should be converted to True
    assert settings.getbool("MISSING", default=True) is True

def test_getbool_invalid_value_raises():
    settings = BaseSettings({"FLAG": "abc"})
    with pytest.raises(ValueError):
        settings.getbool("FLAG")

def test_getcomposite_with_base():
    # Prepare base and override settings
    base_dict = {"base_key": "base_val"}
    override_dict = {"override_key": "override_val"}
    settings = BaseSettings({
        "COMPOSITE": override_dict,
        "COMPOSITE_BASE": base_dict,
    })
    # Capture deprecation warning
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = settings._getcomposite("COMPOSITE")
        assert any("_BASE settings are deprecated" in str(item.message) for item in w)
    # Result should be a BaseSettings containing both keys
    assert isinstance(result, BaseSettings)
    assert result["base_key"] == "base_val"
    assert result["override_key"] == "override_val"

def test_getcomposite_without_base():
    settings = BaseSettings({"SIMPLE": 42})
    result = settings._getcomposite("SIMPLE")
    assert result == 42
