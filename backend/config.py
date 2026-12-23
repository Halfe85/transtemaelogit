"""Only systemd-decrypted credentials are accepted; no plaintext defaults."""
from dataclasses import dataclass, field
from pathlib import Path
import json
import os
import re

@dataclass(frozen=True)
class Config:
    app_dsn: str = field(repr=False)
    vault_dsn: str = field(repr=False)
    service_token: str = field(repr=False)
    wrapping_key: bytes = field(repr=False)

    @classmethod
    def load(cls):
        directory = os.environ.get("CREDENTIALS_DIRECTORY")
        if not directory:
            raise RuntimeError("Missing systemd credential directory")
        data = json.loads((Path(directory) / "backend.json").read_text())
        token = data["service_token"]
        key = bytes.fromhex(data["wrapping_key"])
        if not re.fullmatch(r"[a-f0-9]{64}", token) or len(key) != 32:
            raise RuntimeError("Invalid backend credential")
        if not data["app_dsn"] or not data["vault_dsn"] or data["app_dsn"] == data["vault_dsn"]:
            raise RuntimeError("Separate application and vault connections required")
        return cls(data["app_dsn"], data["vault_dsn"], token, key)
