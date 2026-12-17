import hashlib
import secrets

from pwdlib import PasswordHash


# Configure Argon2 password hashing
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hasher.verify(password, hashed_password)


# Generate a cryptographically random session token
def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


# Store a hash of the session token in the database
def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


# Perform password verification even when an account doesn't exist
DUMMY_HASH = hash_password(secrets.token_urlsafe(32))
