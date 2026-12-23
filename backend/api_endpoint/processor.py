from .route import RouteRegistry
from ..errors import BackendError

class EndpointProcessor:
    def __init__(self, database, auth):
        self._auth = auth
        self.registry = RouteRegistry(database)

    def execute(self, request, sessionid):
        rule = self.registry.resolve(request)
        if rule.requires_auth:
            session = self._auth.session(sessionid)
            if rule.required_role and session["role"] != rule.required_role:
                raise BackendError("FORBIDDEN", 403)
        # Dispatch only explicitly implemented module actions.
        if request.content_key == "auth":
            return self._auth.execute(request.action_key, request.content_data, sessionid)
        raise BackendError("UNKNOWN_ROUTE", 404)
