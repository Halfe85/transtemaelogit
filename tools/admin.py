"""Local owner-only commands; do not expose as API endpoints."""
import argparse
import getpass
import json
import os
import secrets
import subprocess
import uuid
from backend.auth.helper import hash_password, normalize_username
from backend.sec.helper import seal, key_aad

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["init-vault", "create-user"])
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("Run locally as root")
    import psycopg
    if args.action == "init-vault":
        cfg = json.loads(subprocess.check_output(["systemd-creds", "decrypt", "--name=backend.json",
                                                  "/etc/transtema/backend.enc", "-"]))
        dsn = getpass.getpass("Vault OWNER DSN (not vault_reader): ")
        version = 1
        wrapped = seal(bytes.fromhex(cfg["wrapping_key"]), secrets.token_bytes(32), key_aad(version))
        with psycopg.connect(dsn) as conn:
            conn.execute("INSERT INTO vault.encryption_keys(version,wrapped_key,active) VALUES (%s,%s,true)",
                         (version, wrapped))
        print("Vault initialized.")
    else:
        dsn = getpass.getpass("Application OWNER DSN: ")
        username = normalize_username(input("Username: "))
        role = input("Role (member/board/chair/system_admin): ")
        pw = getpass.getpass("Password (at least 12 characters): ")
        if not username or role not in {"member","board","chair","system_admin"} or not 12 <= len(pw) <= 1024:
            raise SystemExit("Invalid user details")
        if pw != getpass.getpass("Confirm password: "):
            raise SystemExit("Passwords differ")
        with psycopg.connect(dsn) as conn:
            conn.execute("INSERT INTO portal.users(id,username,password_hash,role) VALUES (%s,%s,%s,%s)",
                         (uuid.uuid4(), username, hash_password(pw), role))
        print("User created.")

if __name__ == "__main__":
    main()
