from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from db import get_db
from model.member import Member
from service.auth_service import authenticate_member
from utils.dependencies import get_current_member
from utils.schemas import MemberResponse
from utils.security import create_access_token


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Authenticate a member and return an access token.
    """

    member = authenticate_member(
        db,
        form_data.username,
        form_data.password
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not member.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive."
        )

    access_token = create_access_token(member.mid)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=MemberResponse)
def get_my_profile(
    current_member: Member = Depends(get_current_member)
):
    """
    Return the currently authenticated member.
    """

    return current_member
