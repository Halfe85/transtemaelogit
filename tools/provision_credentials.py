"""Run locally as root. Creates a host-encrypted credential, never plaintext on disk."""
import getpass
import json
import os
from pathlib import Path
import re
import secrets
import subprocess

def main():
    if os.geteuid() != 0:
        raise SystemExit("Run locally as root")
    target = Path("/etc/transtema/backend.enc")
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if target.exists():
        raise SystemExit("Credential already exists; refusing to overwrite the vault wrapping key")
    app = getpass.getpass("Application runtime PostgreSQL DSN: ")
    vault = getpass.getpass("Vault read-only PostgreSQL DSN: ")
    token = getpass.getpass("Frontend service token (64 lowercase hex chars): ")
    if not app or not vault or app == vault or not re.fullmatch(r"[a-f0-9]{64}", token):
        raise SystemExit("Invalid credential input")
    data = json.dumps({"app_dsn": app, "vault_dsn": vault,
                       "service_token": token, "wrapping_key": secrets.token_hex(32)})
    os.umask(0o077)
    subprocess.run(["systemd-creds", "encrypt", "--with-key=host", "--name=backend.json", "-", str(target)],
                   input=data.encode(), check=True)
    target.chmod(0o600)
    print("Encrypted credential created. Preserve the host key and wrapping key in a protected recovery plan.")

if __name__ == "__main__":
    main()
