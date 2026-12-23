from dataclasses import dataclass
from types import MappingProxyType
from .helper import valid_login, valid_empty
from ..errors import BackendError

# DB controls availability and optional additional role restrictions.
# Code controls actual executable targets and minimum authentication.
CODE_ROUTES = {
    ("loadscript", "auth", "login"): (False, valid_login),
    ("loadcontent", "auth", "session"): (True, valid_empty),
    ("loadscript", "auth", "logout"): (True, valid_empty),
    ("loadscript", "auth", "refresh"): (True, valid_empty),
}

@dataclass(frozen=True)
class Rule:
    requires_auth: bool
    required_role: str | None

class RouteRegistry:
    def __init__(self, database):
        self._db = database
        self._rules = MappingProxyType({})

    def reload(self):
        rules = {}
        for row in self._db.execute("endpoint", "load_routes"):
            key = (row["content_path"], row["content_key"], row["action_key"])
            if key not in CODE_ROUTES:
                raise RuntimeError("Database contains an unsupported ContentLoader route")
            minimum, _ = CODE_ROUTES[key]
            if (minimum and not row["requires_auth"]) or (row["required_role"] and not row["requires_auth"]):
                raise RuntimeError("Insecure ContentLoader route configuration")
            rules[key] = Rule(row["requires_auth"], row["required_role"])
        self._rules = MappingProxyType(rules)

    def resolve(self, request):
        key = (request.content_path, request.content_key, request.action_key)
        rule = self._rules.get(key)
        if rule is None:
            raise BackendError("UNKNOWN_ROUTE", 404)
        _, validator = CODE_ROUTES[key]
        if not validator(request.content_data):
            raise BackendError("INVALID_PAYLOAD", 400)
        return rule
