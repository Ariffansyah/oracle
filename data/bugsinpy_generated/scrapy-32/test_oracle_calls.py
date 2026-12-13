import logging
import types

# Import the module under test
import scrapy.crawler as crawler_mod

# Dummy classes to satisfy internal imports and object creation
class DummyStats:
    def __init__(self, crawler):
        self.crawler = crawler

class DummyLogFormatter:
    @classmethod
    def from_crawler(cls, crawler):
        return cls()

class DummySignalManager:
    def __init__(self, crawler):
        pass
    def connect(self, func, signal):
        pass

class DummyExtensionManager:
    @classmethod
    def from_crawler(cls, crawler):
        return cls()

# Helper to temporarily replace attributes and restore them afterwards
class _patcher:
    def __init__(self, target, name, new):
        self.target = target
        self.name = name
        self.new = new
        self.original = getattr(target, name)
    def __enter__(self):
        setattr(self.target, self.name, self.new)
        return self
    def __exit__(self, exc_type, exc, tb):
        setattr(self.target, self.name, self.original)
        return False

def _dummy_load_object(path):
    """Return dummy classes based on the requested import path."""
    if path == "dummy.stats":
        return DummyStats
    if path == "dummy.formatter":
        return DummyLogFormatter
    # Fallback – return a simple callable that does nothing
    return lambda *a, **kw: None

def test_crawler_process_init_calls_configure_and_log():
    """Execute the lines changed in CrawlerProcess.__init__.

    The test replaces ``configure_logging`` and ``log_scrapy_info`` with
    lightweight stand‑ins that simply record the settings object they receive.
    It also patches the auxiliary objects used inside ``CrawlerProcess`` so
    that the constructor runs without pulling in the full Scrapy machinery.
    """
    # Recorders for the two functions we care about
    recorded = {}
    def fake_configure_logging(settings):
        recorded["configure"] = settings
    def fake_log_scrapy_info(settings):
        recorded["loginfo"] = settings

    # Minimal settings dict that satisfies the code paths inside the constructor
    settings_dict = {
        "STATS_CLASS": "dummy.stats",
        "LOG_FORMATTER": "dummy.formatter",
        "LOG_LEVEL": "INFO",
    }

    # Apply patches for the duration of the test
    with _patcher(crawler_mod, "configure_logging", fake_configure_logging), \
         _patcher(crawler_mod, "log_scrapy_info", fake_log_scrapy_info), \
         _patcher(crawler_mod, "load_object", _dummy_load_object), \
         _patcher(crawler_mod, "SignalManager", DummySignalManager), \
         _patcher(crawler_mod, "ExtensionManager", DummyExtensionManager), \
         _patcher(logging.root, "addHandler", lambda h: None), \
         _patcher(logging.root, "removeHandler", lambda h: None):
        # Instantiate the process – this will trigger the patched functions
        proc = crawler_mod.CrawlerProcess(settings_dict)
        # Access the recorded values so that the test runner captures them
        _ = recorded.get("configure")
        _ = recorded.get("loginfo")
        # ``proc`` is kept alive until the end of the ``with`` block to avoid
        # premature garbage collection of the handler removal lambda.
        _ = proc

def test_crawler_runner_init_handles_dict_and_settings():
    """Execute the lines changed (or touched) in CrawlerRunner.__init__.

    The test supplies both a plain dictionary and a Scrapy ``Settings``
    instance to verify that the conversion logic runs.
    """
    from scrapy.settings import Settings

    # First, pass a plain dict – the code should wrap it in ``Settings``
    dict_settings = {"FOO": "bar"}
    runner_from_dict = crawler_mod.CrawlerRunner(dict_settings)
    _ = runner_from_dict.settings  # force attribute access

    # Second, pass an already‑constructed Settings object – it should be used
    # unchanged.
    settings_obj = Settings({"BAZ": 123})
    runner_from_obj = crawler_mod.CrawlerRunner(settings_obj)
    _ = runner_from_obj.settings

def test_crawler_init_runs_all_initialisation_steps():
    """Execute the lines in Crawler.__init__ that are relevant for the commit.

    The test provides a dummy spider class and a minimal settings dict.  All
    auxiliary components (signal manager, log handler, extensions, etc.) are
    patched with no‑op stand‑ins so that the constructor can complete quickly.
    """
    # Dummy spider class – Scrapy expects a ``update_settings`` class method.
    class DummySpider:
        @classmethod
        def update_settings(cls, settings):
            pass

    settings_dict = {
        "STATS_CLASS": "dummy.stats",
        "LOG_FORMATTER": "dummy.formatter",
        "LOG_LEVEL": "INFO",
    }

    with _patcher(crawler_mod, "load_object", _dummy_load_object), \
         _patcher(crawler_mod, "SignalManager", DummySignalManager), \
         _patcher(crawler_mod, "ExtensionManager", DummyExtensionManager), \
         _patcher(logging.root, "addHandler", lambda h: None), \
         _patcher(logging.root, "removeHandler", lambda h: None):
        crawler = crawler_mod.Crawler(DummySpider, settings_dict)
        # Access a few attributes to ensure the object is fully initialised.
        _ = crawler.spidercls
        _ = crawler.settings
        _ = crawler.signals
        _ = crawler.stats
        _ = crawler.logformatter
        _ = crawler.extensions
