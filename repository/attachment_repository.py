from sqlalchemy.orm import Session

from model.attachment import MemberAttachment




def create_attachment(db: Session, attachment: MemberAttachment):
    """
    Add an attachment record to the current database transaction.
    """
    db.add(attachment)
    db.flush()

    return attachment


def get_member_attachments(db: Session, member_id: int):
    """
    Retrieve a member's attachments, newest first.
    """
    return (
        db.query(MemberAttachment)
        .filter(MemberAttachment.member_id == member_id)
        .order_by(MemberAttachment.id.desc())
        .all()
    )


def get_attachment_by_id(db: Session, attachment_id: int):
    """
    Retrieve one attachment using its database ID.
    """
    return (
        db.query(MemberAttachment)
        .filter(MemberAttachment.id == attachment_id)
        .first()
    )


def delete_attachment(db: Session, attachment: MemberAttachment):
    """
    Mark an attachment record for deletion.
    """
    db.delete(attachment)
    db.flush()
