import requests
import geopandas as gpd
from shapely.geometry import Point

def geocode_address_google(address, api_key):
    """
    Geocode an address using the Google Geocoding API.

    Parameters:
        address (str): The address to geocode.
        api_key (str): Your Google Cloud API key with access to the Geocoding API.

    Returns:
        tuple: (latitude, longitude) coordinates of the address.
    """
    print(f"Geocoding address: {address}")
    api_url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        "address": address,
        "key": api_key
    }
    headers = {
        "User-Agent": "Stream/1.0 (hirdcasey@gmail.com)"
    }
    response = requests.get(api_url, params=params, headers=headers)
    print(f"Got response: {response}")
    response.raise_for_status()
    results = response.json()
    print(f"Got results: {results}")
    
    if results['status'] == 'OK' and results['results']:
        location = results['results'][0]['geometry']['location']
        return location['lat'], location['lng']
    else:
        raise ValueError(f"Address '{address}' could not be geocoded. Status: {results['status']}")


def geocode_address_openstreetmap(address):
    """
    Geocode an address using a geocoding API.
    """
    api_url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "json",
        "addressdetails": 1,
        "limit": 1
    }
    response = requests.get(api_url, params=params)
    response.raise_for_status()
    results = response.json()
    
    if results:
        return float(results[0]['lat']), float(results[0]['lon'])
    else:
        raise ValueError(f"Address '{address}' could not be geocoded.")

def find_zoning_info(address, zoning_geojson_path):
    """
    Find the zoning information for a given address.
    """
    # Geocode the address
    from dotenv import load_dotenv
    import os
    load_dotenv()
    google_maps_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    lat, lon = geocode_address_google(address, google_maps_api_key)
    # lat, lon = geocode_address_openstreetmap(address)
    address_point = Point(lon, lat)
    
    # Load the zoning GIS data
    zoning_gdf = gpd.read_file(zoning_geojson_path)
    
    # Ensure coordinate reference systems (CRS) match
    if zoning_gdf.crs != "EPSG:4326":
        zoning_gdf = zoning_gdf.to_crs("EPSG:4326")
    
    # Check which zone contains the address
    for _, zone in zoning_gdf.iterrows():
        if address_point.within(zone.geometry):
            return zone
    
    return None

if __name__ == "__main__":
    # Example usage
    zoning_geojson_path = "./tables/fake_db/Zoning_Districts_20241125.geojson"  # Replace with your GeoJSON file path
    address = "3453 17th St, San Francisco, CA"  # Replace with the address you want to query
    
    try:
        zoning_info = find_zoning_info(address, zoning_geojson_path)
        if zoning_info is not None:
            print("Zoning Info:")
            print(zoning_info)
        else:
            print("No zoning information found for this address.")
    except Exception as e:
        print(f"Error: {e}")
