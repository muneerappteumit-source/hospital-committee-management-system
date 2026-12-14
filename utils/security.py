import os
from pathlib import Path
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash


# Load environment variables directly from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


# Password hashing.
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password using the recommended secure algorithm."""
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its stored hash."""
    return password_hash.verify(plain_password, hashed_password)


def _get_jwt_settings():
    """Load and validate JWT settings when token operations are needed."""
    secret_key = os.getenv("JWT_SECRET_KEY")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    expire_minutes = int(
        os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    if not secret_key or len(secret_key) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY must contain at least 32 characters."
        )

    if algorithm != "HS256":
        raise RuntimeError(
            "Only the HS256 JWT algorithm is supported."
        )

    if expire_minutes <= 0:
        raise RuntimeError(
            "JWT_ACCESS_TOKEN_EXPIRE_MINUTES must be greater than zero."
        )

    return secret_key, algorithm, expire_minutes


def create_access_token(member_id: int) -> str:
    """Generate a JWT access token for an authenticated member."""
    secret_key, algorithm, expire_minutes = _get_jwt_settings()

    now = datetime.now(timezone.utc)
    expiration = now + timedelta(minutes=expire_minutes)

    payload = {
        "sub": str(member_id),
        "iat": now,
        "exp": expiration,
    }

    return jwt.encode(
        payload,
        secret_key,
        algorithm=algorithm,
    )


def verify_access_token(token: str) -> dict:
    """Verify and decode a JWT access token."""
    secret_key, algorithm, _ = _get_jwt_settings()

    return jwt.decode(
        token,
        secret_key,
        algorithms=[algorithm],
        options={"require": ["sub", "iat", "exp"]},
    )
