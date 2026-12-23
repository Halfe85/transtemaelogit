PURPOSES = {
    "active_key": ("vault", "SELECT version,wrapped_key FROM vault.encryption_keys WHERE active", "one"),
    "key_version": ("vault", "SELECT version,wrapped_key FROM vault.encryption_keys WHERE version=%s", "one"),
}
