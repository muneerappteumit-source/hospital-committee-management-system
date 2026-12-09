from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import Response
from sqlalchemy.orm import Session

from db import get_db
from model.member import Member
from service import member_service, file_service
from utils.dependencies import get_current_member, get_current_admin
from utils.schemas.member import (
    MemberCreate,
    MemberUpdate,
    MemberSelfUpdate,
    MemberResponse,
)


router = APIRouter(
    prefix="/api/members",
    tags=["Members"],
)


# ---------------------------------------------------------
# MEMBER DIRECTORY
# ---------------------------------------------------------

@router.get(
    "/",
    response_model=list[MemberResponse],
)
def get_members(
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return member_service.get_members(db)


@router.get(
    "/{member_id}",
    response_model=MemberResponse,
)
def get_member(
    member_id: int,
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    member = member_service.get_member(db, member_id)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found",
        )

    return member


# ---------------------------------------------------------
# ADMIN MEMBER MANAGEMENT
# ---------------------------------------------------------

@router.post(
    "/",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_member(
    data: MemberCreate,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return member_service.create_member(db, data)


@router.put(
    "/me/profile/",
    response_model=MemberResponse,
)
def update_own_profile(
    data: MemberSelfUpdate,
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return member_service.update_own_profile(
        db,
        current_member,
        data,
    )


@router.put(
    "/{member_id}",
    response_model=MemberResponse,
)
def update_member(
    member_id: int,
    data: MemberUpdate,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    # Prevent an administrator from deactivating their own account.
    if member_id == current_admin.mid and data.is_active is False:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own administrator account",
        )

    member = member_service.update_member(db, member_id, data)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found",
        )

    return member


@router.delete(
    "/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_member(
    member_id: int,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    if member_id == current_admin.mid:
        raise HTTPException(
            status_code=400,
            detail="You cannot delete your own administrator account",
        )

    deleted = member_service.remove_member(db, member_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Member not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------
# PROFILE PICTURE UPLOAD
# ---------------------------------------------------------

@router.post(
    "/me/profile-picture/",
    response_model=MemberResponse,
)
def upload_profile_picture(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return file_service.upload_profile_picture(
        db,
        current_member,
        file,
    )


@router.post(
    "/{member_id}/profile-picture/",
    response_model=MemberResponse,
)
def upload_member_profile_picture(
    member_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return file_service.upload_member_profile_picture(
        db,
        member_id,
        file,
    )


# ---------------------------------------------------------
# DOCUMENT UPLOAD
# ---------------------------------------------------------

@router.post("/me/documents/")
def upload_member_document(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return file_service.upload_member_document(
        db,
        current_member,
        file,
        document_type,
    )


@router.post("/{member_id}/documents/")
def upload_admin_member_documents(
    member_id: int,
    files: list[UploadFile] = File(...),
    document_types: list[str] = Form(...),
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return file_service.upload_member_documents(
        db,
        member_id,
        files,
        document_types,
    )


# ---------------------------------------------------------
# MEMBER DOCUMENTS
# ---------------------------------------------------------

@router.get("/me/documents/")
def list_own_documents(
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return file_service.list_member_documents(
        db,
        current_member,
    )


@router.get("/me/documents/{attachment_id}/download")
def download_own_document(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return file_service.download_member_document(
        db,
        current_member,
        attachment_id,
    )


@router.delete("/me/documents/{attachment_id}")
def delete_own_document(
    attachment_id: int,
    db: Session = Depends(get_db),
    current_member: Member = Depends(get_current_member),
):
    return file_service.delete_member_document(
        db,
        current_member,
        attachment_id,
    )


# ---------------------------------------------------------
# ADMIN DOCUMENT MANAGEMENT
# ---------------------------------------------------------

@router.get("/{member_id}/documents/")
def list_admin_member_documents(
    member_id: int,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return file_service.list_admin_member_documents(
        db,
        member_id,
    )


@router.get("/{member_id}/documents/{attachment_id}/download")
def download_admin_member_document(
    member_id: int,
    attachment_id: int,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return file_service.download_admin_member_document(
        db,
        member_id,
        attachment_id,
    )


@router.delete("/{member_id}/documents/{attachment_id}")
def delete_admin_member_document(
    member_id: int,
    attachment_id: int,
    db: Session = Depends(get_db),
    current_admin: Member = Depends(get_current_admin),
):
    return file_service.delete_admin_member_document(
        db,
        member_id,
        attachment_id,
    )
