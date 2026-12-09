from sqlalchemy import Column, String, CHAR, TIMESTAMP, text, func
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import relationship

from db import Base


class Country(Base):
    __tablename__ = "countries"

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

    iso_code = Column(
        CHAR(2),
        nullable=True,
        unique=True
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

    districts = relationship(
        "District",
        back_populates="country"
    )

    members = relationship(
        "Member",
        back_populates="country"
    )
