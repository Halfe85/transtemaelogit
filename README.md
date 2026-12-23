# Transtema – backend foundation

Python backend for the association portal. Development only; does not replace the running Admidio installation. No Interface, ClusterSystems, KeyManager, PHP or direct browser-to-database calls.

## Architecture

Angular SSR (on the Pi) → internal HTTP ContentLoader → webserver → api_endpoint → module main → processor → route → helper. Database uses main → processor → route → purpose → connector. The route selects the permitted purpose, the purpose defines parameterized SQL and the target connection. No arbitrary SQL is accepted from the frontend.

- webserver: FastAPI/Uvicorn, bound to 127.0.0.1:3100 by the supplied entry point.
- api_endpoint: loads enabled content_path/content_key/action_key rows from PostgreSQL into an immutable in-process registry on boot. Code allowlist defines actual targets and minimum authentication; database can disable or restrict them. Restart after registry changes.
- auth: Argon2id password hashing, case-normalized usernames, random 256-bit opaque session tokens, SHA-256 token digests in DB, 8-hour absolute expiry, token rotation, logout, active-user validation.
- sec: AES-256-GCM with fresh random nonces and record context as authenticated associated data. Keys remain versioned, wrapped in the separate PostgreSQL vault; a host-protected wrapping key unlocks them. Internal only, not exposed to frontend.
- database: main, processor, route, helper, connector and purpose; separate PostgreSQL connections for app/vault. No raw SQL supplied by client.

## ContentLoader v1 (new foundation)

POST /api/content/loadscript or /api/content/loadcontent. Header Authorization: Bearer <server-service-token>. For authenticated actions include sessionid header with opaque token. Only the SSR server should hold these values; the browser must not receive the service token. No JWT or MachineID flow is implemented yet (existing JellyTaku contract requires adaptation). No CORS or public API. Do not expose port 3100 in Caddy/router.

Example login (values are placeholders):

```json
{"content_path":"loadscript","content_key":"auth","action_key":"login","content_data":{"username":"testuser","password":"<password>"}}
```

Supported routes:

| Path | Key | Action | Data | Auth |
|---|---|---|---|---|
| loadscript | auth | login | username, password | service credential |
| loadcontent | auth | session | {} | service + session |
| loadscript | auth | refresh | {} | service + session |
| loadscript | auth | logout | {} | service + session |

Responses use { "success": true, "data": ... } or { "success": false, "error": {"code": "..."} }. The SSR must hold session tokens securely, implement browser CSRF checks, secure HttpOnly cookies and avoid logging credentials. Refresh rotates the session token without extending its absolute expiry.

## Local setup (Ubuntu Server)

This is a development foundation, not an automated installer. Use a separate test DB and test data. Do not modify the running Admidio DB or Caddy configuration.

1. Install PostgreSQL, Python 3.12+, venv and systemd credential tooling. Create separate databases (e.g. transtema and vault), each with its own non-runtime owner. Create LOGIN roles portal_runtime and vault_reader with different strong credentials; restrict database CONNECT privileges and network access to the local host. Apply sql/application.sql to transtema as owner and sql/vault.sql to vault as owner. Runtime roles must not own schemas/tables, inherit owner roles, or be superusers. Use a trusted local PostgreSQL connection with authentication.
2. Clone branch/backend into /opt/transtema-backend. Create dedicated non-login service user/group transtema. Keep source and venv root-owned and readable by the service user. From root-owned source, run python3 -m venv .venv and .venv/bin/pip install -r requirements.txt.
3. Generate a unique 64-hex service token locally and configure it separately in the future SSR service. In the backend root run sudo .venv/bin/python -m tools.provision_credentials. Enter the two runtime DSNs and service token at hidden prompts. This creates /etc/transtema/backend.enc using systemd-creds host encryption; it includes the runtime DB credentials, service token and wrapping key. No plaintext disk file. Never overwrite this file when data exists. Protect both its recovery copy and host encryption material.
4. Run sudo .venv/bin/python -m tools.admin init-vault and enter the vault OWNER DSN at the hidden prompt. Run once. The active key is wrapped before storage in PostgreSQL. Run sudo .venv/bin/python -m tools.admin create-user to make an initial test account using the application OWNER DSN; no default admin/password.
5. Install deploy/transtema-backend.service to /etc/systemd/system/transtema-backend.service; systemctl daemon-reload; systemctl enable --now transtema-backend. Check journalctl -u transtema-backend. curl http://127.0.0.1:3100/healthz must return ready after vault + route startup checks.

## Tests and limitations

Run python -m unittest discover -s tests -v from the backend root after installing requirements and httpx. Tests exercise actual cryptography and ASGI requests with an in-memory database double; they do not validate PostgreSQL grants/SQL execution, real systemd provisioning, Raspberry Pi performance or compatibility with the supplied Angular SSR.

Not production ready: implement and test persistent login rate limiting, TOTP and recovery, audit logging, membership approval, password reset, session cleanup, backup/restore, TLS and authorization for business actions before adding real members. Hashing concurrency is bounded, not a full brute-force defense. Usernames/roles/session metadata are not encrypted at field level; no member personal-data tables exist yet. SEC is ready for explicitly selected sensitive columns; it does not provide full-database encryption. A privileged OS admin/runtime compromise can access decrypted material. No key rotation CLI yet. A host-encrypted credential cannot automatically be recovered on a replacement Pi without a protected recovery strategy. Database and vault contents, .enc files, credentials and personal data must never go to GitHub.
