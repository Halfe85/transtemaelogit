from .purpose import auth, endpoint, sec

ROUTES = {"auth": auth.PURPOSES, "endpoint": endpoint.PURPOSES, "sec": sec.PURPOSES}

def resolve(route, purpose):
    # Route chooses its own allowed purposes; no arbitrary SQL or destinations.
    try:
        return ROUTES[route][purpose]
    except KeyError:
        raise ValueError("Unknown database route or purpose") from None
