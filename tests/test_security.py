import pytest
import jwt

from utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
)


def test_password_hashing():
    password = "TestPassword123!"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)


def test_wrong_password_fails():
    hashed_password = hash_password("CorrectPassword123!")

    assert not verify_password(
        "WrongPassword123!",
        hashed_password
    )


def test_access_token_generation():
    token = create_access_token(1)

    assert isinstance(token, str)
    assert len(token) > 0


def test_access_token_verification():
    token = create_access_token(123)

    payload = verify_access_token(token)

    assert payload["sub"] == "123"
    assert "iat" in payload
    assert "exp" in payload


def test_invalid_access_token_fails():
    with pytest.raises(jwt.InvalidTokenError):
        verify_access_token("invalid.token.value")
