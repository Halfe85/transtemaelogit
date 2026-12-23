from .processor import AuthProcessor

class AuthMain:
    def __init__(self, database):
        self._processor = AuthProcessor(database)

    def execute(self, action, payload, token=None):
        return self._processor.execute(action, payload, token)

    def session(self, token):
        return self._processor.session(token)
