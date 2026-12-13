import pytest
from luigi.contrib import redshift

class DummyCursor:
    def __init__(self):
        self.last_query = None
    def execute(self, query):
        self.last_query = query

def test_s3copytotable_empty_columns():
    cursor = DummyCursor()
    task = redshift.S3CopyToTable()
    task.table = 'mytable'
    task.columns = []
    task.copy_options = ''
    task._credentials = lambda: 'cred'
    task.copy(cursor, 's3://bucket/file')
    assert cursor.last_query is not None
    # When columns are empty, no column list should appear between table name and FROM
    after_table = cursor.last_query.split('COPY')[1]
    assert '(' not in after_table.split('from')[0]

def test_s3copytotable_with_columns():
    cursor = DummyCursor()
    task = redshift.S3CopyToTable()
    task.table = 'mytable'
    task.columns = [('col1', 'type')]
    task.copy_options = ''
    task._credentials = lambda: 'cred'
    task.copy(cursor, 's3://bucket/file')
    assert cursor.last_query is not None
    assert '(col1)' in cursor.last_query

def test_s3copyjsontotable():
    cursor = DummyCursor()
    task = redshift.S3CopyJSONToTable()
    task.table = 'mytable'
    task.jsonpath = 'auto'
    task.copy_options = ''
    task.copy_json_options = ''
    task._credentials = lambda: 'cred'
    task.copy(cursor, 's3://bucket/file')
    assert cursor.last_query is not None
    assert "JSON AS 'auto'" in cursor.last_query
