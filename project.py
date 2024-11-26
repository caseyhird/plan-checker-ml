from pydantic import BaseModel, Field
from typing import Optional

class Project(BaseModel):
    dwelling_unit_height: Optional[float] = Field(None, description="The height of the tallest dwelling unit in feet")
    non_dwelling_unit_height: Optional[float] = Field(None, description="The height of the tallest non-dwelling structure in feet")
    front_setback: Optional[float] = Field(None, description="The front setback of the structure in feet")
    rear_yard_depth: Optional[float] = Field(None, description="The depth of the rear yard of the structure in feet. Measured from the back of the structure to the back of the lot")
    left_side_yard_width: Optional[float] = Field(None, description="The width of the left (facing from back to front of the property) yard of the structure in feet. Measured from the side of the structure to the side of the lot")
    right_side_yard_width: Optional[float] = Field(None, description="The width of the right (facing from back to front of the property) yard of the structure in feet. Measured from the side of the structure to the side of the lot")
    total_lot_depth: Optional[float] = Field(None, description="The depth of the entire lot in feet")
    total_lot_width: Optional[float] = Field(None, description="The width of the entire lot in feet")
    
    @staticmethod
    def get_json_schema() -> dict:        
        base_json = Project.model_json_schema()
        result = {}
        for key, value in base_json['properties'].items():
            result[key] = {"description": value["description"]}
        return result
    
    def get_json_remaining_fields(self) -> dict:
        base_json = self.get_json_schema()
        for key, value in self.model_dump().items():
            if value is not None:
                base_json.pop(key)
        return base_json

# Project.model_json_schema() to get json schema

if __name__ == "__main__":
    project = Project(dwelling_unit_height=25.5, total_lot_width=52.0)