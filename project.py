from pydantic import BaseModel, Field
from typing import Optional

class PlansInfo(BaseModel):
    dwelling_unit_height: Optional[float] = Field(None, description="The height of the tallest dwelling unit in feet")
    non_dwelling_unit_height: Optional[float] = Field(None, description="The height of the tallest non-dwelling structure in feet")
    
    front_setback_depth: Optional[float] = Field(None, description="The depth of the front setback of the structure in feet")
    front_setback_area: Optional[float] = Field(None, description="The area of the front setback of the structure in square feet")
    # Permeable surface definition from 102
    permeable_front_setback_area: Optional[float] = Field(None, description="The area of the front setback with a permeable surface in square feet. Permeable Surfaces are those that allow water to infiltrate the underlying soils. Permeable Surfaces shall include, but not be limited to, vegetative planting beds, porous asphalt, porous concrete, single-sized aggregate, open-jointed blocks, stone, pavers, or brick that are loose-set and without mortar. Permeable Surfaces are required to be contained so neither sediment nor the permeable surface material discharges off the site.")
    unpaved_plant_front_setback_area: Optional[float] = Field(None, description="The area of the front setback that is unpaved and devoted to plant material in square feet")
    
    rear_yard_depth: Optional[float] = Field(None, description="The depth of the rear yard of the structure in feet. Measured from the back of the structure to the back of the lot")
    total_lot_depth: Optional[float] = Field(None, description="The depth of the entire lot in feet")

    left_side_yard_width: Optional[float] = Field(None, description="The width of the left (facing from back to front of the property) yard of the structure in feet. Measured from the side of the structure to the side of the lot")
    right_side_yard_width: Optional[float] = Field(None, description="The width of the right (facing from back to front of the property) yard of the structure in feet. Measured from the side of the structure to the side of the lot")
    total_lot_width: Optional[float] = Field(None, description="The width of the entire lot in feet")
    
    # Usable open space definition from 135.a
    private_usable_open_space_area: Optional[float] = Field(None, description="The area of the private usable open space in square feet. Usable open space shall be composed of an outdoor area or areas designed for outdoor living, recreation or landscaping, including such areas on the ground and on decks, balconies, porches and roofs, which are safe and suitably surfaced and screened. \"Private usable open space\" shall mean an area or areas private to and designed for use by only one dwelling unit (or bedroom in group housing).")
    common_usable_open_space_area: Optional[float] = Field(None, description="The area of the common usable open space in square feet. Usable open space shall be composed of an outdoor area or areas designed for outdoor living, recreation or landscaping, including such areas on the ground and on decks, balconies, porches and roofs, which are safe and suitably surfaced and screened. \"Common usable open space\" shall mean an area or areas designed for use jointly by two or more dwelling units (or bedrooms in group housing).")

    number_of_dwelling_units: Optional[int] = Field(None, description="The number of dwelling units in the project")
    
    @staticmethod
    def get_json_schema() -> dict:        
        base_json = PlansInfo.model_json_schema()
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

class Project(BaseModel):
    plans_info: PlansInfo = Field(..., description="Information about the plans for the project")
    # TODO: I think we'll probably want waivers for runtime eval (tbf these might eventually just be used to determine the rule set, but that's down the line and may not be explainable)
