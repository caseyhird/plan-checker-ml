from shapely.geometry import Point
import requests
from hardcode_approach.retrieval.plans.plans_retriever import PlansRetriever
from hardcode_approach.retrieval.geo.special_use_retriever import SpecialUseRetriever
from hardcode_approach.retrieval.geo.height_bulk_retriever import HeightBulkRetriever
from hardcode_approach.retrieval.geo.zone_retriever import ZoneRetriever
from hardcode_approach.project import Project
import os

class ProjectRetriever:
    def __init__(self, address: str, plans_file: str):
        self.plans_retriever = PlansRetriever(plans_file)
        self.location = self._get_location(address)
        self.special_use_retriever = SpecialUseRetriever(self.location)
        self.height_bulk_retriever = HeightBulkRetriever(self.location)
        self.zone_retriever = ZoneRetriever(self.location)
        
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
        
    # TODO: Implement this method to retrieve the project
    def retrieve_project(self) -> Project:
        raise NotImplementedError("ProjectRetriever.retrieve_project() is not implemented")

if __name__ == "__main__":
    address = "3454 17th St, San Francisco, CA"
    plans_file = "plans/60_Carmelita_plans.pdf"
    project_retriever = ProjectRetriever(address, plans_file)
    print(project_retriever.location)
    print(project_retriever.height_bulk_retriever.retrieve_height_bulk())
    print(project_retriever.special_use_retriever.retrieve_special_uses())
    print(project_retriever.zone_retriever.retrieve_zones())
