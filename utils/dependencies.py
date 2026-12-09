from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import jwt

from db import get_db
from model.member import Member
from utils.security import verify_access_token


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


def get_current_member(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Member:
    """
    Identify the authenticated member from the JWT token.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = verify_access_token(token)
        member_id = int(payload["sub"])

    except (
        jwt.InvalidTokenError,
        KeyError,
        ValueError,
        TypeError
    ):
        raise credentials_exception

    member = (
        db.query(Member)
        .filter(Member.mid == member_id)
        .first()
    )

    if member is None or not member.is_active:
        raise credentials_exception

    return member


def get_current_admin(
    current_member: Member = Depends(get_current_member)
) -> Member:
    """
    Allow access only to administrator accounts.
    """

    if not current_member.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges required"
        )

    return current_member
