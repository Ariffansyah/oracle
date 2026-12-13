import builtins
from luigi.contrib.redshift import S3CopyToTable

class MockCursor:
    def __init__(self):
        self.last_query = None
        self.last_params = None
    def execute(self, query, params):
        self.last_query = query
        self.last_params = params
    def fetchone(self):
        # Return a truthy result so does_table_exist evaluates to True
        return (1,)
    def close(self):
        pass

class MockConnection:
    def cursor(self):
        return MockCursor()

def test_does_table_exist_with_schema():
    # Table name includes a schema component (contains a dot)
    instance = object.__new__(S3CopyToTable)
    instance.table = "my_schema.my_table"
    conn = MockConnection()
    # Execute the method; any exception will cause the test to fail
    instance.does_table_exist(conn)

def test_does_table_exist_without_schema():
    # Table name without a dot
    instance = object.__new__(S3CopyToTable)
    instance.table = "my_table"
    conn = MockConnection()
    instance.does_table_exist(conn)
