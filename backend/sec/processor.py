from .helper import seal, unseal, key_aad, record_aad
from .route import resolve

class SecProcessor:
    def __init__(self, database, wrapping_key):
        self._db = database
        self._wrapping_key = wrapping_key

    def _unwrap(self, row):
        if not row:
            raise RuntimeError("Vault key unavailable")
        version = row["version"]
        key = unseal(self._wrapping_key, bytes(row["wrapped_key"]), key_aad(version))
        if len(key) != 32:
            raise RuntimeError("Invalid vault key")
        return version, key

    def execute(self, action, *, context="", data=b""):
        action = resolve(action)
        if action in {"encrypt", "check"}:
            version, key = self._unwrap(self._db.execute("sec", "active_key"))
            if action == "check":
                return None
            return version.to_bytes(8, "big") + seal(key, data, record_aad(context, version))
        if len(data) < 36:
            raise ValueError("Invalid encrypted record")
        version = int.from_bytes(data[:8], "big")
        _, key = self._unwrap(self._db.execute("sec", "key_version", (version,)))
        return unseal(key, data[8:], record_aad(context, version))
