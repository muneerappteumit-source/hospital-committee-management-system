from sqlalchemy.orm import Session

from repository import reference_repository


def get_countries(db: Session):
    return reference_repository.get_all_countries(db)


def get_districts(db: Session, country_id: int | None = None):
    return reference_repository.get_all_districts(db, country_id)


def get_designations(db: Session):
    return reference_repository.get_all_designations(db)


def get_specialists(db: Session):
    return reference_repository.get_all_specialists(db)
