from sqlalchemy.orm import Session

from model.country import Country
from model.district import District
from model.designation import Designation
from model.specialist import Specialist




def get_all_countries(db: Session):
    """
    Retrieve all countries in alphabetical order.
    """
    return (
        db.query(Country)
        .order_by(Country.name.asc())
        .all()
    )


def get_all_districts(db: Session, country_id: int | None = None):
    """
    Retrieve districts alphabetically, optionally filtered by country.
    """
    query = db.query(District)

    if country_id is not None:
        query = query.filter(District.country_id == country_id)

    return query.order_by(District.name.asc()).all()


def get_all_designations(db: Session):
    """
    Retrieve all designations in database ID order.
    """
    return (
        db.query(Designation)
        .order_by(Designation.id.asc())
        .all()
    )


def get_all_specialists(db: Session):
    """
    Retrieve all specialists in alphabetical order.
    """
    return (
        db.query(Specialist)
        .order_by(Specialist.name.asc())
        .all()
    )
