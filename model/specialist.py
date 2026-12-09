from sqlalchemy import Column, String, Text, TIMESTAMP, text, func
from sqlalchemy.dialects.mysql import BIGINT
from db import Base


class Specialist(Base):
    __tablename__ = "specialists"

    id = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    name = Column(
        String(150),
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

