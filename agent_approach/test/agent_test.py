import logging
import sys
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

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    agent = Agent(project=project_3300)
    agent.evaluate(question="What are the open space requirements for this project?")