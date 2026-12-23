import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def seal(key: bytes, plaintext: bytes, aad: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, aad)

def unseal(key: bytes, packet: bytes, aad: bytes) -> bytes:
    if len(packet) < 28:
        raise ValueError("Invalid ciphertext")
    return AESGCM(key).decrypt(packet[:12], packet[12:], aad)

def key_aad(version: int) -> bytes:
    return f"transtema/vault/v1/{version}".encode()

def record_aad(context: str, version: int) -> bytes:
    if not context or len(context) > 512:
        raise ValueError("Invalid encryption context")
    return f"transtema/data/v1/{version}/{context}".encode()
