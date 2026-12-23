from .connector.postgresql import PostgreSQLConnector
from .processor import DatabaseProcessor

class DatabaseMain:
    def __init__(self, config):
        self._processor = DatabaseProcessor({
            "app": PostgreSQLConnector(config.app_dsn),
            "vault": PostgreSQLConnector(config.vault_dsn),
        })

    def execute(self, route, purpose, params=()):
        return self._processor.execute(route, purpose, params)
