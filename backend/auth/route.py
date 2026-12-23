ROUTES = {"login": "login", "session": "session", "logout": "logout", "refresh": "refresh"}

def resolve(action):
    if action not in ROUTES:
        raise ValueError("Unknown AUTH action")
    return ROUTES[action]
