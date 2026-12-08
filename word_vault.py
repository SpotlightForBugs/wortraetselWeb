import base64
import hashlib

from cryptography.fernet import Fernet


def _cipher(secret_key):
    if not isinstance(secret_key, (str, bytes)) or not secret_key:
        raise RuntimeError("SECRETKEY must be configured to encrypt game words")
    key_material = (
        secret_key.encode("utf-8") if isinstance(secret_key, str) else secret_key
    )
    digest = hashlib.sha256(b"solo-word-session\0" + key_material).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_word(word, secret_key):
    if not isinstance(word, str):
        raise TypeError("word must be a string")
    return _cipher(secret_key).encrypt(word.encode("utf-8")).decode("ascii")


def decrypt_word(token, secret_key):
    if not isinstance(token, str):
        raise TypeError("encrypted word must be a string")
    return _cipher(secret_key).decrypt(token.encode("ascii")).decode("utf-8")
