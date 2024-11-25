from pydantic import BaseModel
from enum import Enum

from models.chat_model import ChatModel
from prompts import COMMERCIAL_TO_RESIDENTIAL_ADAPTIVE_REUSE_PROMPT, IS_CONVERSION_FROM_NONCONFORMING_TO_PERMITTED_RESIDENTIAL_PROMPT, IS_HISTORIC_PROMPT

class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"
    
class Project():
    def __init__(
        self, 
        description: str, 
        file_urls: str, 
        address: str, 
        zoning_districts: list[str], 
        height_bulk_districts: list[str], 
        special_use_districts: list[str], 
        existing_use: str, 
        is_commercial_to_residential_adaptive_reuse: bool | None = None, 
        is_historic: bool | None = None,
        is_conversion_from_nonconforming_to_permitted_residential: bool | None = None
    ):
        self.description = description
        self.file_urls = file_urls
        self.address = address
        self.zoning_districts = zoning_districts
        self.height_bulk_districts = height_bulk_districts
        self.special_use_districts = special_use_districts
        self.existing_use = existing_use
        self.is_commercial_to_residential_adaptive_reuse = is_commercial_to_residential_adaptive_reuse
        self.is_historic = is_historic
        self.is_conversion_from_nonconforming_to_permitted_residential = is_conversion_from_nonconforming_to_permitted_residential
        
        self.chat_model = ChatModel()
        file_url = self.file_urls[0]
        self.chat_model.upsert_file(file_url)
    
    def get_description(self):
        return self.description
    
    def get_zoning_districts(self):
        return self.zoning_districts
    
    def get_height_bulk_districts(self):
        return self.height_bulk_districts
    
    def get_special_use_districts(self):
        return self.special_use_districts
    
    def get_existing_use(self):
        return self.existing_use
    
    # TODO: could just be based on existing_use / other fields?
    def get_is_commercial_to_residential_adaptive_reuse(self):
        if self.is_commercial_to_residential_adaptive_reuse is None:
            prompt = COMMERCIAL_TO_RESIDENTIAL_ADAPTIVE_REUSE_PROMPT.format(project_summary=self.to_string(), existing_use=self.existing_use)
            self.is_commercial_to_residential_adaptive_reuse = self.chat_model.get_bool_response(prompt)
        return self.is_commercial_to_residential_adaptive_reuse
    
    def get_is_historic(self):
        if self.is_historic is None:
            prompt = IS_HISTORIC_PROMPT.format(project_summary=self.to_string(), existing_use=self.existing_use)
            self.is_historic = self.chat_model.get_bool_response(prompt)
        return self.is_historic
    
    # TODO: should be based on zone/use definitions, no need for model. tables are 209 - 210
    def get_is_conversion_from_nonconforming_to_permitted_residential(self):
        if self.is_conversion_from_nonconforming_to_permitted_residential is None:
            prompt = IS_CONVERSION_FROM_NONCONFORMING_TO_PERMITTED_RESIDENTIAL_PROMPT.format(project_summary=self.to_string(), existing_use=self.existing_use)
            self.is_conversion_from_nonconforming_to_permitted_residential = self.chat_model.get_bool_response(prompt)
        return self.is_conversion_from_nonconforming_to_permitted_residential
    
    
class ComplianceResult(BaseModel):
    status: ComplianceStatus
    comments: str