from threading import BoundedSemaphore
from .helper import hash_password, verify_password, new_session, session_digest, normalize_username
from .route import resolve
from ..errors import BackendError
import secrets

class AuthProcessor:
    def __init__(self, database):
        self._db = database
        self._dummy = hash_password(secrets.token_hex(32))
        self._hash_slots = BoundedSemaphore(2)

    def session(self, token):
        digest = session_digest(token)
        row = self._db.execute("auth", "get_session", (digest,)) if digest else None
        if row is None:
            raise BackendError("INVALID_SESSION", 401)
        return row

    def execute(self, action, payload, token=None):
        action = resolve(action)
        if action == "login":
            username, password = normalize_username(payload.get("username")), payload.get("password")
            if not username or not isinstance(password, str) or not 1 <= len(password) <= 1024:
                raise BackendError("INVALID_CREDENTIALS", 401)
            if not self._hash_slots.acquire(blocking=False):
                raise BackendError("BUSY", 429)
            try:
                row = self._db.execute("auth", "user_by_name", (username,))
                valid = verify_password(password, row["password_hash"] if row else self._dummy)
            finally:
                self._hash_slots.release()
            if not row or not valid or not row["active"]:
                raise BackendError("INVALID_CREDENTIALS", 401)
            new = new_session()
            session = self._db.execute("auth", "create_session", (session_digest(new), row["id"]))
            if not session:
                raise BackendError("INVALID_CREDENTIALS", 401)
            return {"sessionid": new, "expires_at": session["expires_at"], "user_id": row["id"], "role": row["role"]}
        current = self.session(token)
        if action == "session":
            return {"user_id": current["id"], "role": current["role"], "expires_at": current["expires_at"]}
        if action == "logout":
            self._db.execute("auth", "revoke_session", (session_digest(token),))
            return {"revoked": True}
        new = new_session()
        result = self._db.execute("auth", "refresh_session", (session_digest(new), session_digest(token)))
        if not result:
            raise BackendError("INVALID_SESSION", 401)
        return {"sessionid": new, "expires_at": result["expires_at"]}
