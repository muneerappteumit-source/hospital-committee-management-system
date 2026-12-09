from sqlalchemy import (
    Column,
    String,
    Text,
    Date,
    TIMESTAMP,
    ForeignKey,
    Index,
    text,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT, TINYINT
from sqlalchemy.orm import relationship

from db import Base


class Member(Base):
    __tablename__ = "members"

    mid = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    code = Column(
        String(20),
        nullable=False,
        unique=True
    )

    name = Column(
        String(150),
        nullable=False
    )

    ddid = Column(
        BIGINT(unsigned=True),
        ForeignKey(
            "designations.id",
            name="fk_member_designation",
            ondelete="RESTRICT",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    email = Column(
        String(191),
        nullable=False,
        unique=True
    )

    password = Column(
        String(255),
        nullable=False
    )

    doj = Column(Date, nullable=True)

    gender = Column(
        String(20),
        nullable=True
    )

    cid = Column(
        BIGINT(unsigned=True),
        ForeignKey(
            "countries.id",
            name="fk_member_country",
            ondelete="RESTRICT",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    did = Column(
        BIGINT(unsigned=True),
        ForeignKey(
            "districts.id",
            name="fk_member_district",
            ondelete="RESTRICT",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    address = Column(Text, nullable=True)

    short_bio = Column(Text, nullable=True)

    is_active = Column(
        TINYINT(1),
        nullable=False,
        server_default=text("1")
    )

    is_admin = Column(
        TINYINT(1),
        nullable=False,
        server_default=text("0")
    )

    profile_pic = Column(
        String(255),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=func.current_timestamp()
    )

    __table_args__ = (
        Index("fk_member_designation", "ddid"),
        Index("fk_member_country", "cid"),
        Index("fk_member_district", "did"),
    )

    designation = relationship(
        "Designation",
        back_populates="members"
    )

    country = relationship(
        "Country",
        back_populates="members"
    )

    district = relationship(
        "District",
        back_populates="members"
    )

    attachments = relationship(
        "MemberAttachment",
        back_populates="member",
        cascade="all, delete-orphan"
    )
