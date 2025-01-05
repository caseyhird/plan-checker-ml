from shapely.geometry import Point
import geopandas as gpd
from hardcode_approach.retrieval.geo.config import Config

"""
This class is used to retrieve the height and bulk information for a given address.

Returns:
    dict: The height and bulk information for the given address.    

Run with this command:
python3 -m hardcode_approach.retrieval.geo.height_bulk_retriever
"""

class HeightBulkRetriever:
    def __init__(self, location: Point):
        self.location = location
        self.height_bulk_geojson_path = Config.height_bulk_geojson_path
        
    # use geojson to get height bulk        
    def retrieve_height_bulk(self) -> dict:
        """
        Find the zoning information for a given address.
        """
        
        # Load the zoning GIS data
        height_bulk_gdf = gpd.read_file(self.height_bulk_geojson_path)
        
        # Ensure coordinate reference systems (CRS) match
        if height_bulk_gdf.crs != "EPSG:4326":
            height_bulk_gdf = height_bulk_gdf.to_crs("EPSG:4326")
        
        # Check which zone contains the address
        for _, zone in height_bulk_gdf.iterrows():
            if self.location.within(zone.geometry):
                return {"Height & Bulk": zone["height"]}
        
        return None

if __name__ == "__main__":
    # Example usage
    address = "3454 17th St, San Francisco, CA"
    
    try:
        # Create an instance of HeightBulkRetriever
        height_bulk_retriever = HeightBulkRetriever(Point(-122.4230793, 37.7633174))  # Passing 3454 17th St, San Francisco, CA
        height_bulk_info = height_bulk_retriever.retrieve_height_bulk()
        if height_bulk_info is not None:
            print(height_bulk_info)
        else:
            print("No height & bulk information found for this address.")
    except Exception as e:
        print(f"Error: {e}")