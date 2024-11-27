from shapely.geometry import Point

class HeightBulkRetriever:
    def __init__(self, location: Point):
        self.location = location
        
    # use geojson to get height bulk
    def retrieve_height_bulk(self) -> dict:
        raise NotImplementedError("HeightBulkRetriever is not implemented")