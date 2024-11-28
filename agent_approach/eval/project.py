from pydantic import BaseModel
from agent_approach.eval.zone_retriever import ZoneInfo

class Project(BaseModel):
    address: str
    description: str
    zoning_info: ZoneInfo