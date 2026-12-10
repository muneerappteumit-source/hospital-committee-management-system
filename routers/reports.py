from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from db import get_db
from service import report_service
from utils.dependencies import get_current_admin


router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"],
    dependencies=[Depends(get_current_admin)],
)


# Existing JSON report endpoints

@router.get("/member-summary/")
def get_member_summary(
    db: Session = Depends(get_db),
):
    return report_service.get_member_summary(db)


@router.get("/by-designation/")
def get_members_by_designation(
    db: Session = Depends(get_db),
):
    return report_service.get_members_by_designation(db)


@router.get("/by-district/")
def get_members_by_district(
    db: Session = Depends(get_db),
):
    return report_service.get_members_by_district(db)


@router.get("/gender-summary/")
def get_member_gender_summary(
    db: Session = Depends(get_db),
):
    return report_service.get_member_gender_summary(db)


@router.get("/member-details/")
def get_member_details(
    db: Session = Depends(get_db),
):
    return report_service.get_member_details(db)


# Reusable PDF download response

def _pdf_response(pdf_file, filename: str):
    return StreamingResponse(
        pdf_file,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        },
    )


# PDF download endpoints

@router.get("/member-summary/pdf/")
def download_member_summary_pdf(
    db: Session = Depends(get_db),
):
    pdf_file = report_service.generate_member_summary_pdf(db)
    return _pdf_response(pdf_file, "member-summary-report.pdf")


@router.get("/by-designation/pdf/")
def download_members_by_designation_pdf(
    db: Session = Depends(get_db),
):
    pdf_file = report_service.generate_members_by_designation_pdf(db)
    return _pdf_response(pdf_file, "members-by-designation-report.pdf")


@router.get("/by-district/pdf/")
def download_members_by_district_pdf(
    db: Session = Depends(get_db),
):
    pdf_file = report_service.generate_members_by_district_pdf(db)
    return _pdf_response(pdf_file, "members-by-district-report.pdf")


@router.get("/gender-summary/pdf/")
def download_member_gender_summary_pdf(
    db: Session = Depends(get_db),
):
    pdf_file = report_service.generate_member_gender_summary_pdf(db)
    return _pdf_response(pdf_file, "member-gender-summary-report.pdf")


@router.get("/member-details/pdf/")
def download_member_details_pdf(
    db: Session = Depends(get_db),
):
    pdf_file = report_service.generate_member_details_pdf(db)
    return _pdf_response(pdf_file, "member-details-report.pdf")
