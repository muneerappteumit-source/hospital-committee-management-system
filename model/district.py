from sqlalchemy import (
    Column,
    String,
    TIMESTAMP,
    ForeignKey,
    UniqueConstraint,
    text,
    func,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import relationship

from db import Base


class District(Base):
    __tablename__ = "districts"

    id = Column(
        BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True
    )

    country_id = Column(
        BIGINT(unsigned=True),
        ForeignKey(
            "countries.id",
            name="fk_district_country",
            ondelete="RESTRICT",
            onupdate="CASCADE"
        ),
        nullable=False
    )

    name = Column(
        String(150),
        nullable=False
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
        UniqueConstraint(
            "country_id",
            "name",
            name="unique_district_country"
        ),
    )

    country = relationship(
        "Country",
        back_populates="districts"
    )

    members = relationship(
        "Member",
        back_populates="district"
    )
