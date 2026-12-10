from sqlalchemy.orm import Session

from repository import report_repository
from utils.pdf_reports import generate_report_pdf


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


def generate_member_summary_pdf(db: Session):
    return generate_report_pdf(
        "Member Summary Report",
        [
            ("total_members", "Total Members"),
            ("active_members", "Active Members"),
            ("inactive_members", "Inactive Members"),
            ("administrators", "Administrators"),
            ("regular_members", "Regular Members"),
        ],
        get_member_summary(db),
    )


def generate_members_by_designation_pdf(db: Session):
    return generate_report_pdf(
        "Members by Designation Report",
        [
            ("designation_id", "ID"),
            ("designation", "Designation"),
            ("total_members", "Total Members"),
            ("active_members", "Active Members"),
            ("inactive_members", "Inactive Members"),
        ],
        get_members_by_designation(db),
    )


def generate_members_by_district_pdf(db: Session):
    return generate_report_pdf(
        "Members by District Report",
        [
            ("district_id", "ID"),
            ("district", "District"),
            ("country", "Country"),
            ("total_members", "Total Members"),
            ("active_members", "Active Members"),
            ("inactive_members", "Inactive Members"),
        ],
        get_members_by_district(db),
    )


def generate_member_gender_summary_pdf(db: Session):
    return generate_report_pdf(
        "Member Gender Summary Report",
        [
            ("gender", "Gender"),
            ("total_members", "Total Members"),
        ],
        get_member_gender_summary(db),
    )


def generate_member_details_pdf(db: Session):
    return generate_report_pdf(
        "Member Details Report",
        [
            ("member_id", "ID"),
            ("member_code", "Member Code"),
            ("member_name", "Member Name"),
            ("email", "Email"),
            ("joining_date", "Joining Date"),
            ("gender", "Gender"),
            ("designation", "Designation"),
            ("district", "District"),
            ("country", "Country"),
            ("is_active", "Active"),
            ("is_admin", "Admin"),
            ("created_at", "Created At"),
        ],
        get_member_details(db),
        detailed=True,
    )
