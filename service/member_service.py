from sqlalchemy.orm import Session
from uuid import uuid4
from utils.schemas import MemberCreate, MemberUpdate
from utils.security import hash_password

from model.member import Member
from model.designation import Designation
from model.country import Country
from model.district import District

from repository import member_repository




def check_email_available(db: Session, email: str, exclude_member_id: int | None = None):
    """
    Check whether an email address is available for use.
    """
    existing_member = member_repository.get_member_by_email(db, email)

    if existing_member is None:
        return True

    if exclude_member_id is not None and existing_member.mid == exclude_member_id:
        return True

    return False


def validate_member_references(
    db: Session,
    designation_id: int,
    country_id: int | None,
    district_id: int | None
):
    """
    Validate designation, country, and district selections.
    """
    designation = db.query(Designation).filter(
        Designation.id == designation_id
    ).first()

    if designation is None:
        return False, "Selected designation does not exist."

    if country_id is not None:
        country = db.query(Country).filter(
            Country.id == country_id
        ).first()

        if country is None:
            return False, "Selected country does not exist."

    if district_id is not None:
        district = db.query(District).filter(
            District.id == district_id
        ).first()

        if district is None:
            return False, "Selected district does not exist."

        if country_id is None or district.country_id != country_id:
            return False, "Selected district does not belong to the selected country."

    return True, None


from utils.schemas import MemberCreate, MemberUpdate
from utils.security import hash_password


def create_member(db: Session, data: MemberCreate) -> Member:
    """
    Validate and create a new committee member.
    """

    # Check email uniqueness.
    if not check_email_available(db, str(data.email)):
        raise ValueError("This email address is already registered.")

    # Validate designation, country and district.
    valid, error = validate_member_references(
        db,
        data.ddid,
        data.cid,
        data.did
    )

    if not valid:
        raise ValueError(error)

    # Prepare member information.
    member_data = data.model_dump(
        exclude={
            "password",
            "is_active"
        }
    )

    member = Member(
        code=f"TEMP-{uuid4().hex[:12]}",
        **member_data,
        password=hash_password(data.password),
        is_active=data.is_active
    )

    try:
        # Insert the member temporarily to obtain its database ID.
        from repository import member_repository

        member_repository.create_member(db, member)

        # Preserve the original member-code numbering rule.
        member.code = f"C_{member.mid - 3:03d}"

        db.commit()
        db.refresh(member)

        return member

    except Exception:
        db.rollback()
        raise


def get_members(db: Session) -> list[Member]:
    """
    Retrieve all committee members.
    """
    return member_repository.get_all_members(db)


def get_member(db: Session, member_id: int) -> Member | None:
    """
    Retrieve one committee member by database ID.
    """
    return member_repository.get_member_by_id(
        db,
        member_id
    )


def update_member(
    db: Session,
    member_id: int,
    data: MemberUpdate
) -> Member | None:
    """
    Update an existing member while preserving unchanged fields.
    """

    member = member_repository.get_member_by_id(
        db,
        member_id
    )

    if member is None:
        return None

    updates = data.model_dump(exclude_unset=True)

    try:
        # Check email uniqueness.
        if "email" in updates:
            if not check_email_available(
                db,
                str(updates["email"]),
                exclude_member_id=member_id
            ):
                raise ValueError(
                    "This email address is already registered."
                )

        # Validate the effective reference selections.
        if any(
            field in updates
            for field in ("ddid", "cid", "did")
        ):
            designation_id = updates.get("ddid", member.ddid)
            country_id = updates.get("cid", member.cid)
            district_id = updates.get("did", member.did)

            valid, error = validate_member_references(
                db,
                designation_id,
                country_id,
                district_id
            )

            if not valid:
                raise ValueError(error)

        # Hash a new password before saving.
        if "password" in updates:
            updates["password"] = hash_password(
                updates["password"]
            )

        # Apply only the supplied changes.
        for field, value in updates.items():
            setattr(member, field, value)

        member_repository.update_member(db, member)

        db.commit()
        db.refresh(member)

        return member

    except Exception:
        db.rollback()
        raise




def remove_member(db: Session, member_id: int) -> bool:
    """
    Delete a member by ID.

    Returns False if the member does not exist.
    Returns True after a successful deletion.
    """
    member = member_repository.get_member_by_id(db, member_id)

    if member is None:
        return False

    try:
        member_repository.delete_member(db, member)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def update_own_profile(db: Session, member: Member, data):
    """
    Update the editable profile fields of the logged-in member.
    """
    updates = data.model_dump(exclude_unset=True)

    if "email" in updates:
        if not check_email_available(
            db,
            str(updates["email"]),
            exclude_member_id=member.mid
        ):
            raise ValueError("This email address is already registered.")

    allowed_fields = {
        "name",
        "email",
        "doj",
        "gender",
        "address",
        "short_bio"
    }

    try:
        for field, value in updates.items():
            if field in allowed_fields:
                setattr(member, field, value)

        member_repository.update_member(db, member)
        db.commit()
        db.refresh(member)

        return member

    except Exception:
        db.rollback()
        raise


