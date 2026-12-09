from sqlalchemy import (
    Column,
    String,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import relationship

from db import Base


class MemberAttachment(Base):
    __tablename__ = "member_attachments"

    id = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    member_id = Column(
        BIGINT(unsigned=True),
        ForeignKey(
            "members.mid",
            name="fk_attachment_member",
            ondelete="CASCADE",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    document_type = Column(
        String(100),
        nullable=False
    )

    original_name = Column(
        String(255),
        nullable=False
    )

    file_path = Column(
        String(500),
        nullable=False
    )

    mime_type = Column(
        String(100),
        nullable=True
    )

    file_size = Column(
        BIGINT(unsigned=True),
        nullable=True
    )

    uploaded_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP")
    )

    __table_args__ = (
        Index("fk_attachment_member", "member_id"),
    )

    member = relationship(
        "Member",
        back_populates="attachments"
    )
