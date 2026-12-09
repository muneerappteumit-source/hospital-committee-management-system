from sqlalchemy.orm import Session

from repository import report_repository


def get_member_summary(db: Session):
    return report_repository.get_member_summary(db)


def get_members_by_designation(db: Session):
    return report_repository.get_members_by_designation(db)


def get_members_by_district(db: Session):
    return report_repository.get_members_by_district(db)


def get_member_gender_summary(db: Session):
    return report_repository.get_member_gender_summary(db)


def get_member_details(db: Session):
    return report_repository.get_member_details(db)
