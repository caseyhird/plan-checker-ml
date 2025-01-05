from shapely.geometry import Point
import geopandas as gpd
from hardcode_approach.retrieval.geo.config import Config

"""
This class is used to retrieve the zone information for a given address.

Returns:
    dict: The zone information for the given address.
    None: If no zone information is found for the given address.

Run with this command:
python3 -m hardcode_approach.retrieval.geo.zone_retriever
"""

class ZoningRetriever:
    def __init__(self, location: Point):
        self.location = location
        self.zone_geojson_path = Config.zone_geojson_path

    # use geojson to get zones
    def retrieve_zoning(self) -> dict:
        zone_gdf = gpd.read_file(self.zone_geojson_path)
        for _, zone in zone_gdf.iterrows():
            if self.location.within(zone.geometry):
                return zone["zoning_sim"], zone["codesectio"], zone["gen"]
        return None

if __name__ == "__main__":
    # Example usage
    address = "3454 17th St, San Francisco, CA"
    zone_retriever = ZoningRetriever(Point(-122.4230793, 37.7633174))
    print(zone_retriever.retrieve_zones())  