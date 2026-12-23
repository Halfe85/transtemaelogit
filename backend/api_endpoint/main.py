from .processor import EndpointProcessor

class EndpointMain:
    def __init__(self, database, auth):
        self._processor = EndpointProcessor(database, auth)

    def load_routes(self):
        self._processor.registry.reload()

    def dispatch(self, request, sessionid):
        return self._processor.execute(request, sessionid)
