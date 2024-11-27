from shapely.geometry import Point

class SpecialUseRetriever:
    def __init__(self, location: Point):
        self.location = location

    # use geojson to get special uses
    def retrieve_special_uses(self) -> dict:
        raise NotImplementedError("SpecialUseRetriever is not implemented")
