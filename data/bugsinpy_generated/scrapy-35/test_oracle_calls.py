import importlib
import warnings

# Simple settings stand‑in that mimics Scrapy's Settings API used in the function
class DummySettings(dict):
    def get(self, key, default=None):
        # dict.get already behaves like the Settings.get we need
        return super().get(key, default)

    def frozencopy(self):
        # Return a shallow copy – the real Settings returns an immutable copy,
        # but the function only passes it to ``from_settings`` which we control.
        return self.copy()

# Helper to patch the ``scrapy.crawler`` module for each test
def _patch_crawler(fake_loader_cls, fake_path_assertion=None):
    crawler = importlib.import_module('scrapy.crawler')
    # ``load_object`` should receive the path we expect and return the dummy class
    def fake_load_object(path):
        if fake_path_assertion is not None:
            fake_path_assertion(path)
        return fake_loader_cls
    crawler.load_object = fake_load_object
    # ``verifyClass`` is a no‑op for the test – we trust the dummy class
    crawler.verifyClass = lambda iface, cls: None
    # ``ISpiderLoader`` can be any base class; using ``object`` is sufficient
    crawler.ISpiderLoader = object
    return crawler

def test_loader_preferred_when_both_keys_set():
    """When both SPIDER_LOADER_CLASS and SPIDER_MANAGER_CLASS are present,
    the loader class defined by SPIDER_LOADER_CLASS must be used (new behaviour).
    """
    settings = DummySettings()
    settings['SPIDER_LOADER_CLASS'] = 'loader_path'
    settings['SPIDER_MANAGER_CLASS'] = 'manager_path'

    class DummyLoader:
        @classmethod
        def from_settings(cls, frozen_settings):
            # Return a sentinel value so we can assert the call succeeded
            return 'loader_instance'

    # Ensure the path passed to ``load_object`` is the loader one
    def assert_path(path):
        assert path == 'loader_path', f'Expected loader_path, got {path}'

    crawler = _patch_crawler(DummyLoader, fake_path_assertion=assert_path)

    result = crawler._get_spider_loader(settings)
    assert result == 'loader_instance'

def test_deprecation_warning_and_fallback_to_manager():
    """Only SPIDER_MANAGER_CLASS is set – the function should emit a deprecation
    warning and fall back to that class.
    """
    settings = DummySettings()
    settings['SPIDER_MANAGER_CLASS'] = 'manager_path'

    class DummyLoader:
        @classmethod
        def from_settings(cls, frozen_settings):
            return 'manager_instance'

    def assert_path(path):
        assert path == 'manager_path', f'Expected manager_path, got {path}'

    crawler = _patch_crawler(DummyLoader, fake_path_assertion=assert_path)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        result = crawler._get_spider_loader(settings)
        assert result == 'manager_instance'
        # The deprecation warning must be present
        assert any('SPIDER_MANAGER_CLASS option is deprecated' in str(w.message) for w in caught), 'Deprecation warning not emitted'

def test_loader_only_no_warning():
    """Only SPIDER_LOADER_CLASS is set – no warning should be emitted and the
    loader class should be used.
    """
    settings = DummySettings()
    settings['SPIDER_LOADER_CLASS'] = 'loader_path'

    class DummyLoader:
        @classmethod
        def from_settings(cls, frozen_settings):
            return 'loader_only_instance'

    def assert_path(path):
        assert path == 'loader_path', f'Expected loader_path, got {path}'

    crawler = _patch_crawler(DummyLoader, fake_path_assertion=assert_path)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        result = crawler._get_spider_loader(settings)
        assert result == 'loader_only_instance'
        # No deprecation warning should appear
        assert not any('SPIDER_MANAGER_CLASS option is deprecated' in str(w.message) for w in caught), 'Unexpected deprecation warning'
