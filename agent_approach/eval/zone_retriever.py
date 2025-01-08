import os
import requests
from pydantic import BaseModel
from shapely.geometry import Point
from agent_approach.eval.geo.special_use_retriever import SpecialUseRetriever
from agent_approach.eval.geo.height_bulk_retriever import HeightBulkRetriever
from agent_approach.eval.geo.zoning_retriever import ZoningRetriever

"""
This class is used to retrieve the zone information for a given address.

Run with this command:
python3 -m agent_approach.eval.zone_retriever_with_geojson
""" 


class ZoneInfo(BaseModel):
    zoning_district: str # enum?
    height_bulk_district: str
    special_use_districts: list[str]
    district_type: str
    codesection: str

class ZoneRetriever:
    def __init__(self, address: str):
        self.address = address
        self.location = self._get_location(address)
        self.special_use_retriever = SpecialUseRetriever(self.location)
        self.height_bulk_retriever = HeightBulkRetriever(self.location)
        self.zoning_retriever = ZoningRetriever(self.location)

    def _get_location(self, address: str) -> Point:
        """
        Geocode an address using the Google Geocoding API.

        Parameters:
            address (str): The address to geocode.
            api_key (str): Your Google Cloud API key with access to the Geocoding API.

        Returns:
            tuple: (latitude, longitude) coordinates of the address.
        """
        api_url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            "address": address,
            "key": os.getenv("GOOGLE_MAPS_API_KEY")
        }
        response = requests.get(api_url, params=params)
        response.raise_for_status()
        results = response.json()

        if results['status'] == 'OK' and results['results']:
            location = results['results'][0]['geometry']['location']
            return Point(location['lng'], location['lat'])
        else:
            raise ValueError(f"Address '{address}' could not be geocoded. Status: {results['status']}")
        
    def _retrieve_height_bulk(self) -> dict:
        return self.height_bulk_retriever.retrieve_height_bulk()
    
    def _retrieve_special_use(self) -> dict:
        return self.special_use_retriever.retrieve_special_uses()
    
    def _retrieve_zoning(self) -> dict:
        return self.zoning_retriever.retrieve_zoning()
        
    def get_zoning_info(self) -> ZoneInfo:
        height_bulk = self._retrieve_height_bulk()
        special_use = self._retrieve_special_use()
        zoning = self._retrieve_zoning()
        result = {
            "height_bulk_district": height_bulk,
            "special_use_districts": special_use,
            "zoning_district": zoning[0],
            "codesection": zoning[1],
            "district_type": zoning[2]
        }

        return ZoneInfo(**result)
    
if __name__ == "__main__":
    # Example usage
    address = "2859 Harrison Street"
    city = "San Francisco"
    state = "CA"
    zone_retriever = ZoneRetriever(address + ", " + city + ", " + state)
    print(zone_retriever.get_zoning_info())  