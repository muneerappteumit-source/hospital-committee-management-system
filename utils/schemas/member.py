from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field



class MemberBase(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    ddid: int = Field(gt=0)
    email: EmailStr
    doj: date | None = None
    gender: str | None = Field(default=None, max_length=20)
    cid: int = Field(gt=0)
    did: int = Field(gt=0)
    address: str | None = None
    short_bio: str | None = None


class MemberCreate(MemberBase):
    password: str = Field(min_length=8, max_length=128)
    is_active: bool = True


class MemberUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    ddid: int | None = Field(default=None, gt=0)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    doj: date | None = None
    gender: str | None = Field(default=None, max_length=20)
    cid: int | None = Field(default=None, gt=0)
    did: int | None = Field(default=None, gt=0)
    address: str | None = None
    short_bio: str | None = None
    is_active: bool | None = None


class MemberSelfUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    email: EmailStr | None = None
    doj: date | None = None
    gender: str | None = Field(default=None, max_length=20)
    address: str | None = None
    short_bio: str | None = None


class MemberResponse(MemberBase):
    mid: int
    code: str
    is_active: bool
    is_admin: bool
    profile_pic: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
