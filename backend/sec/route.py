def resolve(action):
    if action not in {"encrypt", "decrypt", "check"}:
        raise ValueError("Unknown SEC action")
    return action
