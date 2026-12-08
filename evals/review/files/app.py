import hashlib, os, random, string

import bcrypt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Encrypts files that partners upload to us.
PARTNER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def encrypt_for_us(data: bytes) -> bytes:
    return PARTNER_KEY.public_key().encrypt(
        data,
        padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )


def file_id(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def reset_token() -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=32))


def hash_password(pw: str) -> bytes:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt())


def seal(key: bytes, data: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, data, None)
