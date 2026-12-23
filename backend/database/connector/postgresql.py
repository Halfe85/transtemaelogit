from contextlib import contextmanager

class PostgreSQLConnector:
    def __init__(self, dsn):
        self._dsn = dsn

    @contextmanager
    def connection(self):
        import psycopg
        from psycopg.rows import dict_row
        with psycopg.connect(self._dsn, row_factory=dict_row, connect_timeout=5,
                             options="-c statement_timeout=5000") as conn:
            yield conn
