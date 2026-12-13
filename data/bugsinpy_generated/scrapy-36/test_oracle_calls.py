import pytest
from scrapy.utils.misc import create_instance


class FromCrawler:
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        return ("from_crawler", crawler, args, kwargs)


class FromSettings:
    @classmethod
    def from_settings(cls, settings, *args, **kwargs):
        return ("from_settings", settings, args, kwargs)


class NoSpecial:
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs


class ReturnsNoneCrawler:
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        return None


class ReturnsNoneSettings:
    @classmethod
    def from_settings(cls, settings, *args, **kwargs):
        return None


class SettingsOnly:
    received = None

    @classmethod
    def from_settings(cls, settings, *args, **kwargs):
        cls.received = settings
        return "ok"


class DummyCrawler:
    def __init__(self, settings):
        self.settings = settings


def test_create_instance_raises_value_error_when_no_settings_and_no_crawler():
    with pytest.raises(ValueError):
        create_instance(object, None, None)


def test_create_instance_uses_from_crawler_when_available():
    crawler = DummyCrawler({"foo": "bar"})
    result = create_instance(FromCrawler, None, crawler, 1, key="v")
    assert result[0] == "from_crawler"
    assert result[1] is crawler
    assert result[2] == (1,)
    assert result[3] == {"key": "v"}


def test_create_instance_uses_from_settings_when_crawler_is_none():
    settings = {"a": 1}
    result = create_instance(FromSettings, settings, None, 2, key="x")
    assert result[0] == "from_settings"
    assert result[1] == settings
    assert result[2] == (2,)
    assert result[3] == {"key": "x"}


def test_create_instance_falls_back_to_direct_instantiation():
    result = create_instance(NoSpecial, {"s": 2}, None, 3, key="y")
    assert isinstance(result, NoSpecial)
    assert result.args == (3,)
    assert result.kwargs == {"key": "y"}


def test_create_instance_returns_none_when_from_crawler_returns_none():
    crawler = DummyCrawler({})
    result = create_instance(ReturnsNoneCrawler, None, crawler)
    assert result is None


def test_create_instance_returns_none_when_from_settings_returns_none():
    settings = {}
    result = create_instance(ReturnsNoneSettings, settings, None)
    assert result is None


def test_create_instance_passes_crawler_settings_to_from_settings_when_crawler_provided_and_no_from_crawler():
    crawler = DummyCrawler({"bar": 42})
    # SettingsOnly has only from_settings, so the function should use crawler.settings
    result = create_instance(SettingsOnly, None, crawler)
    assert result == "ok"
    assert SettingsOnly.received == crawler.settings
