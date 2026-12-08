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


def encrypt_room_words(room, secret_key):
    encrypted = dict(room)
    if "word" in encrypted:
        word = encrypted.pop("word")
        encrypted["word_ciphertext"] = encrypt_word(word, secret_key)
    result = encrypted.get("result")
    if isinstance(result, dict) and "word" in result:
        result = dict(result)
        word = result.pop("word")
        result["word_ciphertext"] = encrypt_word(word, secret_key)
        encrypted["result"] = result
    return encrypted


def decrypt_room_words(room, secret_key):
    decrypted = dict(room)
    encrypted_word = decrypted.pop("word_ciphertext", None)
    if encrypted_word is not None:
        decrypted["word"] = decrypt_word(encrypted_word, secret_key)
    result = decrypted.get("result")
    if isinstance(result, dict):
        result = dict(result)
        encrypted_word = result.pop("word_ciphertext", None)
        if encrypted_word is not None:
            result["word"] = decrypt_word(encrypted_word, secret_key)
            decrypted["result"] = result
    return decrypted
