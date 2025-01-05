from shapely.geometry import Point
import geopandas as gpd
from hardcode_approach.retrieval.geo.config import Config

"""
This class is used to retrieve the special use information for a given address.

Returns:
    dict: The special use information for the given address.
    None: If no special use information is found for the given address.

Run with this command:
python3 -m hardcode_approach.retrieval.geo.special_use_retriever
"""

class SpecialUseRetriever:
    def __init__(self, location: Point):
        self.location = location
        self.special_use_geojson_path = Config.special_use_geojson_path

    # use geojson to get special uses
    def retrieve_special_uses(self) -> dict:
        # Load the zoning GIS data
        special_use_gdf = gpd.read_file(self.special_use_geojson_path)
        
        # Ensure coordinate reference systems (CRS) match
        if special_use_gdf.crs != "EPSG:4326":
            special_use_gdf = special_use_gdf.to_crs("EPSG:4326")   
        
        # Check which zone contains the address
        zones = []
        for _, zone in special_use_gdf.iterrows():
            if self.location.within(zone.geometry):
                zones.append(zone['name'])

        if len(zones) == 0:
            return None
        else:
            return {"Special Use": zones}

if __name__ == "__main__":
    address = "3454 17th St, San Francisco, CA" 

    try:
        special_use_retriever = SpecialUseRetriever(Point(-122.4230793, 37.7633174))
        special_use_info = special_use_retriever.retrieve_special_uses()
        if special_use_info is not None:
            print(special_use_info)
        else:
            print("No special use information found for this address.")
    except Exception as e:
        print(f"Error: {e}")