from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db import get_db
from service import reference_service
from utils.schemas.reference import (
    CountryResponse,
    DistrictResponse,
    DesignationResponse,
    SpecialistResponse,
)


router = APIRouter(
    prefix="/api",
    tags=["Reference Data"],
)


@router.get("/countries/", response_model=list[CountryResponse])
def get_countries(db: Session = Depends(get_db)):
    return reference_service.get_countries(db)


@router.get("/districts/", response_model=list[DistrictResponse])
def get_districts(
    country_id: int | None = None,
    db: Session = Depends(get_db),
):
    return reference_service.get_districts(db, country_id)


@router.get("/designations/", response_model=list[DesignationResponse])
def get_designations(db: Session = Depends(get_db)):
    return reference_service.get_designations(db)


@router.get("/specialists/", response_model=list[SpecialistResponse])
def get_specialists(db: Session = Depends(get_db)):
    return reference_service.get_specialists(db)
