from enum import Enum

class Rule(Enum):
    HEIGHT = "Height"
    BULK = "Bulk"
    FRONT_SETBACK = "Front Setback"
    REAR_YARD = "Rear Yard"
    SIDE_YARD = "Side Yard"
    # TODO: add as we support new rules
