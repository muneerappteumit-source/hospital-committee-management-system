from pydantic import BaseModel, ConfigDict


class SpecialistResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CountryResponse(BaseModel):
    id: int
    name: str
    iso_code: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DesignationResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DistrictResponse(BaseModel):
    id: int
    country_id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
