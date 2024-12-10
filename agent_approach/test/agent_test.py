import logging
import sys
from agent_approach.code_options import Code
from agent_approach.eval.agent import Agent
from agent_approach.eval.project import Project
from agent_approach.eval.zone_retriever import ZoneInfo

project_3300 = Project(
    address="3300 MISSION ST, San Francisco, CA 94103", 
    description="3300 Mission Street currently sits vacant after a June 2016 fire that left the structure uninhabitable. On a lot that is approximately 3,072 sq. ft., the three-story building previously allowed commercial space on the first floor and a combination of 24 Single Room Occupancy (\"SRO\") units and hotel units on the second and third floors. The redevelopment of 3300 Mission will transform the property into a six-story, mixed-used building with approximately 21,700 sq. ft. designed for 35 studio dwelling units that are 100% affordable housing, a residential community space, and 776 sq. ft. of commercial/retail space on the first floor. The redevelopment will preserve the existing three-story façade along Mission and 29th Streets and will connect with the new three-story structure above; the remainder of the building is unsalvageable and will be demolished. Each studio unit will be a minimum of 200 sq. ft. and a maximum size of 350 sq. ft. and feature its own private bathroom and kitchen. The AMI range will be 30% to 80%, and the project is maximizing the unit yield by adding three stories that respect the existing building and fit with the scale of buildings in surrounding areas. The project is eligible for and will utilize AB2011 streamlined entitlement approvals. It will also utilize the State Density Bonus Law to obtain three additional stories and four waivers.", 
    zoning_info=ZoneInfo(
        zoning_district="NCD - mission bernal neighborhood commercial district", 
        height_bulk_district="40-X", 
        special_use_districts=["Mission Alcohol Restrict", "Within 1/4 Mile of an Existing Fringe Financial Service", "Mission Street Formula Retail Restaurant Subdistrict", "Fringe Financial Services RUD"]
    )
)
project_842 = Project(
    address="842 CALIFORNIA ST, San Francisco, CA 94103", 
    description="The approximately 6,085-square-foot project site contains four existing buildings containing a total of five residential units and two commercial units. The height of the existing buildings on the project site ranges from approximately 10 feet to 35 feet. The project sponsor proposes to demolish the four existing buildings and construct an 89-foot-tall (101-foot-tall with elevator penthouse), eight-story residential building with 33 dwelling units. The proposed dwelling unit mix would be 4 three-bedroom units, 11 two-bedroom units, 14 one-bedroom units, and 4 studio units. The proposed building would be approximately 40,949 gross square feet in size and would include a 6,000-gross-square-foot subterranean garage. The proposed garage, which would be accessed by a 16-foot, 4-inch curb cut on Joice Street, would include 9 vehicular parking spaces and 34 Class 1 bicycle parking spaces. The project would provide approximately 1,693 square feet of private usable open space via balconies and 1,732 square feet of common usable open space via a common roof deck. The proposed sidewalk on Joice Street in front of the project site would be widened to 4 feet, 6 inches. The project would remove three trees on the project site. Project construction would require approximately 2,800 cubic yards of excavation with a maximum depth of approximately 25 feet below ground surface. Construction duration is estimated for 24 months. The proposed building foundation would be drilled piers. Pursuant to California Government Code Section 65915, the project sponsor has elected to use the State Density Bonus Law and has requested waivers from the Planning Code for Front Setback (Section 132), Rear Yard (Section 134), Dwelling Unit Exposure (Section 140), Height Limit (Section 260) to accommodate the additional units.", 
    zoning_info=ZoneInfo(
        zoning_district="RM-4 - residential- mixed, high density",
        height_bulk_district="65-A", 
        special_use_districts=["Within 1/4 Mile of an Existing Fringe Financial Service", "Nob Hill", "Group Housing Special Use District", "Priority Equity Geographies SUD"]
    )
)
project_5214 = Project(
    address="5214 Diamond Heights Blvd, San Francisco, CA 94131",
    description="The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested.",
    zoning_info=ZoneInfo(
        zoning_district="NC-S - neighborhood commercial, shopping center",
        height_bulk_district="40-X",
        special_use_districts=["Central Neighborhoods Large Residence", "Family and Senior Housing Opportunity SUD"]
    )
)
project_1918 = Project(
    address="1918 powell st, San Francisco, CA 94133",
    description="Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process.",
    zoning_info=ZoneInfo(
        zoning_district="RM-2 - residential- mixed, moderate density",
        height_bulk_district="40-X",
        special_use_districts=["Telegraph Hill-NB Residential"]
    )
)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    agent = Agent(project=project_842, code=Code.SF_PLANNING_CODE)
    agent.evaluate(question="What are the front setback requirements for this project?")
