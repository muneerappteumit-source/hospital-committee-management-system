import zipfile
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from docx import Document
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from model.member import Member
from model.attachment import MemberAttachment
from repository import member_repository, attachment_repository


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROFILE_PICTURE_DIR = PROJECT_ROOT / "uploads" / "profile_pictures"
DOCUMENT_DIR = PROJECT_ROOT / "uploads" / "member_documents"

MAX_IMAGE_SIZE = 5 * 1024 * 1024
MAX_DOCUMENT_SIZE = 10 * 1024 * 1024
MAX_TOTAL_DOCUMENT_SIZE = 50 * 1024 * 1024
MAX_BULK_FILES = 10


# ---------------------------------------------------------
# DOCX SECURITY VALIDATION
# ---------------------------------------------------------

def _is_safe_docx(contents: bytes) -> bool:
    try:
        with zipfile.ZipFile(BytesIO(contents)) as archive:
            entries = archive.infolist()

            if len(entries) > 1000:
                return False

            total_size = 0

            for entry in entries:
                if entry.flag_bits & 0x1:
                    return False

                total_size += entry.file_size

                if total_size > 50 * 1024 * 1024:
                    return False

                if entry.file_size > 0 and entry.compress_size == 0:
                    return False

                if (
                    entry.compress_size > 0
                    and entry.file_size / entry.compress_size > 100
                ):
                    return False

            names = archive.namelist()

            if "[Content_Types].xml" not in names:
                return False

            if "word/document.xml" not in names:
                return False

        Document(BytesIO(contents))
        return True

    except Exception:
        return False


# ---------------------------------------------------------
# PROFILE PICTURE VALIDATION AND STORAGE
# ---------------------------------------------------------

def _save_profile_picture(db: Session, member: Member, file: UploadFile):
    contents = file.file.read(MAX_IMAGE_SIZE + 1)

    if len(contents) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must not exceed 5 MB"
        )

    try:
        image = Image.open(BytesIO(contents))
        image.verify()

        image = Image.open(BytesIO(contents))
        image_format = image.format

        allowed_formats = {
            "JPEG": "JPEG",
            "PNG": "PNG",
            "WEBP": "WEBP"
        }

        if image_format not in allowed_formats:
            raise HTTPException(
                status_code=400,
                detail="Only JPEG, PNG, and WebP images are allowed"
            )

        if image.width > 6000 or image.height > 6000:
            raise HTTPException(
                status_code=400,
                detail="Image dimensions must not exceed 6000 x 6000 pixels"
            )

        image.load()

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image"
        )

    PROFILE_PICTURE_DIR.mkdir(parents=True, exist_ok=True)

    extension = {
        "JPEG": ".jpg",
        "PNG": ".png",
        "WEBP": ".webp"
    }[image_format]

    filename = f"{uuid4().hex}{extension}"
    file_path = PROFILE_PICTURE_DIR / filename

    if image_format == "JPEG" and image.mode not in ("RGB", "L"):
        image = image.convert("RGB")

    try:
        image.save(
            file_path,
            format=allowed_formats[image_format],
            optimize=True
        )

        member.profile_pic = f"uploads/profile_pictures/{filename}"

        db.commit()
        db.refresh(member)

        return member

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save profile picture"
        )


def upload_profile_picture(db: Session, member: Member, file: UploadFile):
    return _save_profile_picture(db, member, file)


def upload_member_profile_picture(
    db: Session,
    member_id: int,
    file: UploadFile
):
    member = member_repository.get_member_by_id(db, member_id)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return _save_profile_picture(db, member, file)


# ---------------------------------------------------------
# DOCUMENT VALIDATION
# ---------------------------------------------------------

DOCUMENT_MIME_TYPES = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".doc": "application/msword",
    ".docx": (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    )
}

ALLOWED_DOCUMENT_EXTENSIONS = set(DOCUMENT_MIME_TYPES)


def _prepare_document(file: UploadFile, document_type: str):
    document_type = document_type.strip()

    if not document_type or len(document_type) > 100:
        raise HTTPException(
            status_code=400,
            detail="Document type must contain 1 to 100 characters"
        )

    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_DOCUMENT_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, JPG, PNG, DOC and DOCX files are allowed"
        )

    contents = file.file.read(MAX_DOCUMENT_SIZE + 1)

    if len(contents) > MAX_DOCUMENT_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Document must not exceed 10 MB"
        )

    valid_format = False

    if extension == ".pdf":
        valid_format = contents.startswith(b"%PDF-")

    elif extension in {".jpg", ".jpeg"}:
        valid_format = contents.startswith(b"\xff\xd8\xff")

    elif extension == ".png":
        valid_format = contents.startswith(b"\x89PNG\r\n\x1a\n")

    elif extension == ".doc":
        valid_format = contents.startswith(
            b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
        )

    elif extension == ".docx":
        valid_format = _is_safe_docx(contents)

    if not valid_format:
        raise HTTPException(
            status_code=400,
            detail="The file content does not match its extension or is invalid"
        )

    return {
        "document_type": document_type,
        "original_name": original_name,
        "extension": extension,
        "contents": contents,
        "mime_type": DOCUMENT_MIME_TYPES[extension]
    }


# ---------------------------------------------------------
# DOCUMENT RESPONSE
# ---------------------------------------------------------

def _document_response(attachment: MemberAttachment):
    return {
        "id": attachment.id,
        "document_type": attachment.document_type,
        "original_name": attachment.original_name,
        "file_size": attachment.file_size,
        "mime_type": attachment.mime_type,
        "uploaded_at": attachment.uploaded_at
    }


# ---------------------------------------------------------
# SINGLE DOCUMENT UPLOAD
# ---------------------------------------------------------

def upload_member_document(
    db: Session,
    member: Member,
    file: UploadFile,
    document_type: str
):
    prepared = _prepare_document(file, document_type)

    DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}{prepared['extension']}"
    file_path = DOCUMENT_DIR / filename

    try:
        file_path.write_bytes(prepared["contents"])

        attachment = MemberAttachment(
            member_id=member.mid,
            document_type=prepared["document_type"],
            original_name=prepared["original_name"],
            file_path=f"uploads/member_documents/{filename}",
            mime_type=prepared["mime_type"],
            file_size=len(prepared["contents"])
        )

        attachment_repository.create_attachment(db, attachment)

        db.commit()
        db.refresh(attachment)

        return {
            "message": "Document uploaded successfully",
            "document": _document_response(attachment)
        }

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save the document"
        )


# ---------------------------------------------------------
# BULK DOCUMENT UPLOAD
# ---------------------------------------------------------

def upload_member_documents(
    db: Session,
    member_id: int,
    files: list[UploadFile],
    document_types: list[str]
):
    member = member_repository.get_member_by_id(db, member_id)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one document is required"
        )

    if len(files) != len(document_types):
        raise HTTPException(
            status_code=400,
            detail="Each document must have a document type"
        )

    if len(files) > MAX_BULK_FILES:
        raise HTTPException(
            status_code=400,
            detail="You can upload a maximum of 10 documents at once"
        )

    prepared_documents = []
    total_size = 0

    for file, document_type in zip(files, document_types):
        prepared = _prepare_document(file, document_type)

        total_size += len(prepared["contents"])

        if total_size > MAX_TOTAL_DOCUMENT_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Combined document size must not exceed 50 MB"
            )

        prepared_documents.append(prepared)

    DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

    saved_paths = []
    attachments = []

    try:
        for prepared in prepared_documents:
            filename = f"{uuid4().hex}{prepared['extension']}"
            file_path = DOCUMENT_DIR / filename

            file_path.write_bytes(prepared["contents"])
            saved_paths.append(file_path)

            attachment = MemberAttachment(
                member_id=member.mid,
                document_type=prepared["document_type"],
                original_name=prepared["original_name"],
                file_path=f"uploads/member_documents/{filename}",
                mime_type=prepared["mime_type"],
                file_size=len(prepared["contents"])
            )

            attachment_repository.create_attachment(db, attachment)
            attachments.append(attachment)

        db.commit()

        for attachment in attachments:
            db.refresh(attachment)

        return {
            "message": "Documents uploaded successfully",
            "documents": [
                _document_response(item)
                for item in attachments
            ]
        }

    except Exception:
        db.rollback()

        for file_path in saved_paths:
            if file_path.exists():
                file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not save the documents"
        )


# ---------------------------------------------------------
# DOCUMENT LISTING
# ---------------------------------------------------------

def list_member_documents(db: Session, member: Member):
    attachments = attachment_repository.get_member_attachments(
        db,
        member.mid
    )

    return [
        _document_response(item)
        for item in attachments
    ]


def list_admin_member_documents(db: Session, member_id: int):
    member = member_repository.get_member_by_id(db, member_id)

    if member is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    attachments = attachment_repository.get_member_attachments(
        db,
        member_id
    )

    return [
        _document_response(item)
        for item in attachments
    ]


# ---------------------------------------------------------
# SECURE DOCUMENT PATH RESOLUTION
# ---------------------------------------------------------

def _resolve_document_path(attachment: MemberAttachment) -> Path:
    private_dir = DOCUMENT_DIR.resolve()
    file_path = (PROJECT_ROOT / attachment.file_path).resolve()

    if not file_path.is_relative_to(private_dir):
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document file not found"
        )

    return file_path


def _get_attachment_for_member(
    db: Session,
    attachment_id: int,
    member_id: int
):
    attachment = (
        db.query(MemberAttachment)
        .filter(
            MemberAttachment.id == attachment_id,
            MemberAttachment.member_id == member_id
        )
        .first()
    )

    if attachment is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return attachment


# ---------------------------------------------------------
# MEMBER DOCUMENT DOWNLOAD
# ---------------------------------------------------------

def download_member_document(
    db: Session,
    member: Member,
    attachment_id: int
):
    attachment = _get_attachment_for_member(
        db,
        attachment_id,
        member.mid
    )

    file_path = _resolve_document_path(attachment)

    return FileResponse(
        path=file_path,
        media_type=attachment.mime_type or "application/octet-stream",
        filename=Path(attachment.original_name).name
    )


def download_admin_member_document(
    db: Session,
    member_id: int,
    attachment_id: int
):
    attachment = _get_attachment_for_member(
        db,
        attachment_id,
        member_id
    )

    file_path = _resolve_document_path(attachment)

    return FileResponse(
        path=file_path,
        media_type=attachment.mime_type or "application/octet-stream",
        filename=Path(attachment.original_name).name
    )


# ---------------------------------------------------------
# DOCUMENT DELETION
# ---------------------------------------------------------

def _delete_document(db: Session, attachment: MemberAttachment):
    file_path = _resolve_document_path(attachment)
    backup_contents = file_path.read_bytes()

    try:
        file_path.unlink()

        attachment_repository.delete_attachment(db, attachment)
        db.commit()

        return {
            "message": "Document deleted successfully",
            "document_id": attachment.id
        }

    except Exception:
        db.rollback()

        if not file_path.exists():
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_bytes(backup_contents)

        raise HTTPException(
            status_code=500,
            detail="Could not delete the document"
        )


def delete_member_document(
    db: Session,
    member: Member,
    attachment_id: int
):
    attachment = _get_attachment_for_member(
        db,
        attachment_id,
        member.mid
    )

    return _delete_document(db, attachment)


def delete_admin_member_document(
    db: Session,
    member_id: int,
    attachment_id: int
):
    attachment = _get_attachment_for_member(
        db,
        attachment_id,
        member_id
    )

    return _delete_document(db, attachment)
