from sqlalchemy.orm import Session

from model.member import Member
from repository import member_repository
from utils.security import verify_password


def authenticate_member(
    db: Session,
    email: str,
    password: str
) -> Member | None:
    """
    Authenticate a member using their email and password.

    Returns the member if credentials are valid.
    Returns None if credentials are invalid.

    Account activation is checked separately by the router.
    """

    member = member_repository.get_member_by_email(
        db,
        email
    )

    if member is None:
        return None

    if not verify_password(password, member.password):
        return None

    return member
