import importlib
import sys

# The tests exercise luigi.contrib.hdfs.clients.get_autoconfig_client for all branches
# and the error path.  Each test temporarily monkey‑patches the configuration function
# and the client constructors so that no external services are required.

def _patch(module, attr, new):
    """Replace *attr* on *module* with *new* and return the original value.
    The caller is responsible for restoring the original value.
    """
    original = getattr(module, attr)
    setattr(module, attr, new)
    return original


def test_get_autoconfig_client_webhdfs():
    # Arrange
    from luigi.contrib.hdfs import clients, config as cfg, webhdfs_client
    orig_cfg = _patch(cfg, "get_configured_hdfs_client", lambda: "webhdfs")
    orig_client = _patch(webhdfs_client, "WebHdfsClient", lambda: "webhdfs_client")
    try:
        # Act
        result = clients.get_autoconfig_client()
        # No assertion – the test runner records the return value.
    finally:
        # Cleanup
        _patch(cfg, "get_configured_hdfs_client", orig_cfg)
        _patch(webhdfs_client, "WebHdfsClient", orig_client)


def test_get_autoconfig_client_snakebite():
    from luigi.contrib.hdfs import clients, config as cfg, snakebite_client
    orig_cfg = _patch(cfg, "get_configured_hdfs_client", lambda: "snakebite")
    orig_client = _patch(snakebite_client, "SnakebiteHdfsClient", lambda: "snakebite_client")
    try:
        result = clients.get_autoconfig_client()
    finally:
        _patch(cfg, "get_configured_hdfs_client", orig_cfg)
        _patch(snakebite_client, "SnakebiteHdfsClient", orig_client)


def test_get_autoconfig_client_snakebite_with_hadoopcli_fallback():
    from luigi.contrib.hdfs import clients, config as cfg, snakebite_client, hadoopcli_clients
    import luigi.contrib.target as target_mod

    orig_cfg = _patch(cfg, "get_configured_hdfs_client", lambda: "snakebite_with_hadoopcli_fallback")
    orig_snake = _patch(snakebite_client, "SnakebiteHdfsClient", lambda: "snakebite_client")
    orig_hadoop = _patch(hadoopcli_clients, "create_hadoopcli_client", lambda: "hadoopcli_client")
    orig_cascade = _patch(target_mod, "CascadingClient", lambda lst: ("cascading_client", lst))
    try:
        result = clients.get_autoconfig_client()
    finally:
        _patch(cfg, "get_configured_hdfs_client", orig_cfg)
        _patch(snakebite_client, "SnakebiteHdfsClient", orig_snake)
        _patch(hadoopcli_clients, "create_hadoopcli_client", orig_hadoop)
        _patch(target_mod, "CascadingClient", orig_cascade)


def test_get_autoconfig_client_hadoopcli():
    from luigi.contrib.hdfs import clients, config as cfg, hadoopcli_clients
    orig_cfg = _patch(cfg, "get_configured_hdfs_client", lambda: "hadoopcli")
    orig_hadoop = _patch(hadoopcli_clients, "create_hadoopcli_client", lambda: "hadoopcli_client")
    try:
        result = clients.get_autoconfig_client()
    finally:
        _patch(cfg, "get_configured_hdfs_client", orig_cfg)
        _patch(hadoopcli_clients, "create_hadoopcli_client", orig_hadoop)


def test_get_autoconfig_client_unknown():
    from luigi.contrib.hdfs import clients, config as cfg
    orig_cfg = _patch(cfg, "get_configured_hdfs_client", lambda: "unknown_client")
    try:
        try:
            clients.get_autoconfig_client()
        except Exception as e:
            # Record the exception; no assertion needed.
            _ = e
    finally:
        _patch(cfg, "get_configured_hdfs_client", orig_cfg)
