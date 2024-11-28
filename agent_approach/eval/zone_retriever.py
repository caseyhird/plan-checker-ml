from pydantic import BaseModel

class ZoneInfo(BaseModel):
    zoning_district: str # enum?
    height_bulk_district: str
    special_use_districts: list[str]

class ZoneRetriever:
    def __init__(self, address: str):
        self.address = address
        
    def get_zoning_info(self) -> ZoneInfo:
        pass
    # TODO:
    # g maps api
    # geojson data
