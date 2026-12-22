# Authentication utilities
import hashlib, secrets, re

PBKDF2_ITERATIONS = 600_000


def hash_password(password: str, salt: str = None) -> tuple:
    """Hash password using PBKDF2-HMAC-SHA256"""
    if salt is None:
        salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt.encode('utf-8'), PBKDF2_ITERATIONS
    ).hex()
    return password_hash, salt


def validate_password(password: str) -> bool:
    """Validate password meets requirements"""
    if len(password) <= 8:
        return False, "Password must be more than 8 characters."
    if not re.search(r'[^A-Za-z0-9]', password):
        return False, "Password must contain at least one special character."
    return True, ""


def validate_username(username: str) -> bool:
    """Validate username meets requirements"""
    if not username or len(username) > 32:
        return False, "Username must be 1-32 characters."
    return True, ""
