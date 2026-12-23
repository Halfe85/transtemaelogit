from .route import resolve
from .helper import execute_purpose

class DatabaseProcessor:
    def __init__(self, connectors):
        self._connectors = connectors

    def execute(self, route, purpose, params=()):
        target, statement, mode = resolve(route, purpose)
        return execute_purpose(self._connectors[target], statement, params, mode)
