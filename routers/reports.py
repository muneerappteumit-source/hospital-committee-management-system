from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from service import report_service
from utils.dependencies import get_current_admin


router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"],
    dependencies=[Depends(get_current_admin)],
)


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
