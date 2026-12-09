
from sqlalchemy.orm import Session

from model.member import Member


def get_all_members(db: Session):
    """
    Retrieve all members, newest first.
    """
    return (
        db.query(Member)
        .order_by(Member.mid.desc())
        .all()
    )


def get_member_by_id(db: Session, member_id: int):
    """
    Retrieve one member using their database ID.
    """
    return (
        db.query(Member)
        .filter(Member.mid == member_id)
        .first()
    )


def get_member_by_email(db: Session, email: str):
    """
    Retrieve one member using their email address.
    """
    return (
        db.query(Member)
        .filter(Member.email == email)
        .first()
    )


def create_member(db: Session, member: Member):
    """
    Add a new member to the current database transaction.
    """
    db.add(member)
    db.flush()

    return member


def update_member(db: Session, member: Member):
    """
    Save changes to an existing member.
    """
    db.add(member)
    db.flush()

    return member


def delete_member(db: Session, member: Member):
    """
    Mark a member for deletion in the current transaction.
    """
    db.delete(member)
    db.flush()
