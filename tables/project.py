from tables.district import DistrictID
from pydantic import BaseModel

class Project(BaseModel):
    address: str
    zoning_district: DistrictID
    height_bulk_district: str
    special_use_districts: list[str]

