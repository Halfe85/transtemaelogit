"""Purpose = fixed operation chosen by route; only parameterized SQL."""
PURPOSES = {
    "user_by_name": ("app", "SELECT id, password_hash, role, active FROM portal.users WHERE username = %s", "one"),
    "create_user": ("app", "INSERT INTO portal.users(id, username, password_hash, role) VALUES (%s,%s,%s,%s)", "none"),
    "create_session": ("app", """INSERT INTO portal.sessions(token_hash,user_id,expires_at)
        SELECT %s,id,now() + interval '8 hours' FROM portal.users WHERE id = %s AND active
        RETURNING expires_at""", "one"),
    "get_session": ("app", """SELECT u.id,u.role,s.expires_at FROM portal.sessions s
        JOIN portal.users u ON u.id=s.user_id
        WHERE s.token_hash=%s AND s.revoked_at IS NULL AND s.expires_at>now() AND u.active""", "one"),
    "revoke_session": ("app", "UPDATE portal.sessions SET revoked_at=now() WHERE token_hash=%s AND revoked_at IS NULL", "none"),
    "refresh_session": ("app", """UPDATE portal.sessions s SET token_hash=%s
        FROM portal.users u WHERE s.token_hash=%s AND s.user_id=u.id AND u.active
        AND s.revoked_at IS NULL AND s.expires_at>now() RETURNING s.expires_at""", "one"),
}
