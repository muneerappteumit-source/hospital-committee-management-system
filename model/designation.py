from sqlalchemy import Column, String, Text, TIMESTAMP, text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import relationship

from db import Base


class Designation(Base):
    __tablename__ = "designations"

    id = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    name = Column(
        String(100),
        nullable=False,
        unique=True
    )

    description = Column(
        Text,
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

    members = relationship(
        "Member",
        back_populates="designation"
    )
