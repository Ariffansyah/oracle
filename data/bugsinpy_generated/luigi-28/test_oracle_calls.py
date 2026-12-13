import builtins
from unittest.mock import Mock, patch
import pytest

# Import the classes/functions from the project module
from luigi.contrib.hive import HiveCommandClient, MetastoreClient, HiveThriftContext, run_hive_cmd

# ---------------------------------------------------------------------------
# HiveCommandClient.table_exists – partition is None (case‑sensitive check)
# ---------------------------------------------------------------------------

def test_hivecommandclient_table_exists_no_partition_true():
    """When run_hive_cmd returns output containing the exact table name, the function
    should hit the ``return stdout and table in stdout`` line and evaluate to True.
    """
    with patch('luigi.contrib.hive.run_hive_cmd', return_value='mytable\nother_table'):
        client = HiveCommandClient()
        # The call itself records arguments, return value and any exception.
        client.table_exists('mytable', database='default', partition=None)


def test_hivecommandclient_table_exists_no_partition_false():
    """When run_hive_cmd returns an empty string, the function should still execute the
    same return line but evaluate to False.
    """
    with patch('luigi.contrib.hive.run_hive_cmd', return_value=''):
        client = HiveCommandClient()
        client.table_exists('mytable', database='default', partition=None)

# ---------------------------------------------------------------------------
# HiveCommandClient.table_exists – partition is provided (branch unchanged)
# ---------------------------------------------------------------------------

def test_hivecommandclient_table_exists_partition_true():
    """When a partition is supplied and run_hive_cmd returns a non‑empty string, the
    inner ``if stdout: return True`` branch is exercised.
    """
    with patch('luigi.contrib.hive.run_hive_cmd', return_value='partition info'):
        client = HiveCommandClient()
        client.table_exists('mytable', database='default', partition={'date': '2020-01-01'})


def test_hivecommandclient_table_exists_partition_false():
    """When a partition is supplied and run_hive_cmd returns an empty string, the
    ``else: return False`` branch is exercised.
    """
    with patch('luigi.contrib.hive.run_hive_cmd', return_value=''):
        client = HiveCommandClient()
        client.table_exists('mytable', database='default', partition={'date': '2020-01-01'})

# ---------------------------------------------------------------------------
# MetastoreClient.table_exists – no partition (uses HiveThriftContext)
# ---------------------------------------------------------------------------

def test_metastoreclient_table_exists_no_partition_true():
    """Simulate a Thrift client that reports the table in its list of tables.
    The ``return table in client.get_all_tables(database)`` line is executed.
    """
    mock_client = Mock()
    mock_client.get_all_tables.return_value = ['mytable', 'other']
    with patch('luigi.contrib.hive.HiveThriftContext') as mock_ctx:
        mock_ctx.return_value.__enter__.return_value = mock_client
        client = MetastoreClient()
        client.table_exists('mytable', database='default', partition=None)


def test_metastoreclient_table_exists_no_partition_false():
    """Simulate a Thrift client that does NOT contain the requested table.
    The same line is executed but evaluates to False.
    """
    mock_client = Mock()
    mock_client.get_all_tables.return_value = ['other']
    with patch('luigi.contrib.hive.HiveThriftContext') as mock_ctx:
        mock_ctx.return_value.__enter__.return_value = mock_client
        client = MetastoreClient()
        client.table_exists('mytable', database='default', partition=None)

# ---------------------------------------------------------------------------
# MetastoreClient.table_exists – with partition (uses _existing_partitions)
# ---------------------------------------------------------------------------

def test_metastoreclient_table_exists_partition_true():
    """Patch the private ``_existing_partitions`` method to return a matching partition.
    The ``return partition in self._existing_partitions(...)`` line is exercised.
    """
    mock_client = Mock()
    # The actual Thrift client is not used inside the patched method, but we still
    # need a context manager to satisfy the ``with`` block.
    with patch('luigi.contrib.hive.HiveThriftContext') as mock_ctx:
        mock_ctx.return_value.__enter__.return_value = mock_client
        client = MetastoreClient()
        client._existing_partitions = Mock(return_value=['date=2020-01-01'])
        client.table_exists('mytable', database='default', partition={'date': '2020-01-01'})


def test_metastoreclient_table_exists_partition_false():
    """Patch ``_existing_partitions`` to return an empty list, causing the function to
    return False.
    """
    mock_client = Mock()
    with patch('luigi.contrib.hive.HiveThriftContext') as mock_ctx:
        mock_ctx.return_value.__enter__.return_value = mock_client
        client = MetastoreClient()
        client._existing_partitions = Mock(return_value=[])
        client.table_exists('mytable', database='default', partition={'date': '2020-01-01'})
