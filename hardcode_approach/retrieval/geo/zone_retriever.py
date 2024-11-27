from shapely.geometry import Point

class ZoneRetriever:
    def __init__(self, location: Point):
        self.location = location

    # use geojson to get zones
    def retrieve_zones(self) -> dict:
        raise NotImplementedError("ZoneRetriever is not implemented")
