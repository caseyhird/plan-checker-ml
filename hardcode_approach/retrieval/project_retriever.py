from shapely.geometry import Point
from retrieval.plans.plans_retriever import PlansRetriever
from retrieval.geo.special_use_retriever import SpecialUseRetriever
from retrieval.geo.height_bulk_retriever import HeightBulkRetriever
from retrieval.geo.zone_retriever import ZoneRetriever
from hardcode_approach.project import Project

class ProjectRetriever:
    def __init__(self, address: str, plans_file: str):
        self.plans_retriever = PlansRetriever(plans_file)
        self.location = self._get_location(address)
        self.special_use_retriever = SpecialUseRetriever(self.location)
        self.height_bulk_retriever = HeightBulkRetriever(self.location)
        self.zone_retriever = ZoneRetriever(self.location)
        
    # TODO: google maps api
    def _get_location(self, address: str) -> Point:
        raise NotImplementedError("ProjectRetriever is not implemented")
        
    def retrieve_project(self) -> Project:
        raise NotImplementedError("ProjectRetriever is not implemented")
