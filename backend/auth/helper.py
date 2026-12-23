import hashlib
import os
import re
import secrets
from cryptography.exceptions import InvalidKey
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

def hash_password(password):
    return Argon2id(salt=os.urandom(16), length=32, iterations=3, lanes=1,
                    memory_cost=65536).derive_phc_encoded(password.encode())

def verify_password(password, encoded):
    try:
        Argon2id.verify_phc_encoded(password.encode(), encoded)
        return True
    except (InvalidKey, ValueError):
        return False

def new_session():
    return secrets.token_hex(32)

def session_digest(token):
    if not isinstance(token, str) or not re.fullmatch(r"[a-f0-9]{64}", token):
        return None
    return hashlib.sha256(token.encode("ascii")).digest()

def normalize_username(value):
    if not isinstance(value, str):
        return None
    value = value.strip().lower()
    return value if re.fullmatch(r"[a-z0-9_.@+-]{3,254}", value) else None
