from project import Project

def get_project(project_id: str) -> Project:
    return {
        "842": Project(
            file_path="./plans/842_California_plans.pdf",
            address="842 CALIFORNIA ST",
            description=
            """
            The approximately 6,085-square-foot project site contains four existing buildings 
            containing a total of five residential units and two commercial units. The height 
            of the existing buildings on the project site ranges from approximately 10 feet to 
            35 feet. The project sponsor proposes to demolish the four existing buildings and 
            construct an 89-foot-tall (101-foot-tall with elevator penthouse), eight-story 
            residential building with 33 dwelling units. The proposed dwelling unit mix would be
            4 three-bedroom units, 11 two-bedroom units, 14 one-bedroom units, and 4 studio units. 
            The proposed building would be approximately 40,949 gross square feet in size and would 
            include a 6,000-gross-square-foot subterranean garage. The proposed garage, which would 
            be accessed by a 16-foot, 4-inch curb cut on Joice Street, would include 9 vehicular 
            parking spaces and 34 Class 1 bicycle parking spaces. The project would provide 
            approximately 1,693 square feet of private usable open space via balconies and 1,732 
            square feet of common usable open space via a common roof deck. The proposed sidewalk 
            on Joice Street in front of the project site would be widened to 4 feet, 6 inches. 
            The project would remove three trees on the project site. Project construction would 
            require approximately 2,800 cubic yards of excavation with a maximum depth of 
            approximately 25 feet below ground surface. Construction duration is estimated for 
            24 months. The proposed building foundation would be drilled piers. Pursuant to 
            California Government Code Section 65915, the project sponsor has elected to use 
            the State Density Bonus Law and has requested waivers from the Planning Code for 
            Front Setback (Section 132), Rear Yard (Section 134), Dwelling Unit Exposure 
            (Section 140), Height Limit (Section 260) to accommodate the additional units.
            """,
            zoning_districts=["RM-4 - residential- mixed, high density"],
            height_bulk_districts=["65-A"],
            special_use_districts=[
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Nob Hill",
                "Group Housing Special Use District",
                "Priority Equity Geographies SUD"
            ]
        ),
        "3300": Project(
            file_path="./plans/3300_Mission_plans.pdf",
            address="3300 MISSION ST",
            description=
            """
            3300 Mission Street currently sits vacant after a June 2016 fire that left the 
            structure uninhabitable. On a lot that is approximately 3,072 sq. ft., the 
            three-story building previously allowed commercial space on the first floor and 
            a combination of 24 Single Room Occupancy ("SRO") units and hotel units on the 
            second and third floors. The redevelopment of 3300 Mission will transform the 
            property into a six-story, mixed-used building with approximately 21,700 sq. ft. 
            designed for 35 studio dwelling units that are 100% affordable housing, a residential 
            community space, and 776 sq. ft. of commercial/retail space on the first floor. 
            The redevelopment will preserve the existing three-story façade along Mission and 
            29th Streets and will connect with the new three-story structure above; the 
            remainder of the building is unsalvageable and will be demolished. Each studio 
            unit will be a minimum of 200 sq. ft. and a maximum size of 350 sq. ft. and feature 
            its own private bathroom and kitchen. The AMI range will be 30% to 80%, and the project
            is maximizing the unit yield by adding three stories that respect the existing 
            building and fit with the scale of buildings in surrounding areas. The project is 
            eligible for and will utilize AB2011 streamlined entitlement approvals. It will also 
            utilize the State Density Bonus Law to obtain three additional stories and four waivers.
            """,
            zoning_districts=["NCD - mission bernal neighborhood commercial district"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Mission Alcohol Restrict",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Mission Street Formula Retail Restaurant Subdistrict",
                "Fringe Financial Services RUD"
            ]
        ),
        "60": Project(
            file_path="./plans/60_Carmelita_plans.pdf",
            address="60 CARMELITA ST",  
            description=
            """
            Certificate of Appropriateness for new dormer at gable roof at rear of property 
            with one new window facing the rear yard. New handrail at front stair.
            """,
            zoning_districts=["RH-2 - residential- house, two family"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of the Fringe Financial Services RUD",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Central Neighborhoods Large Residence",
                "Family and Senior Housing Opportunity SUD"
            ]
        ),
        "2588": Project(
            file_path="./plans/2588_Mission_plans.pdf",            
            address="2588 MISSION ST",
            description=
            """
            The proposal includes new construction of ten-story, approximately 99'-6" tall, 
            178,686 gross square feet (GSF) mixed-use building with 181 dwelling units 
            (including 38 below market rate units), three retail spaces with a total of 3,838 GSF,
            and 1,476 GSF of community space ground floor. The project also includes 138 bicycle 
            parking spaces (123 Class 1 spaces and 15 Class 2 spaces). The project would seek to 
            utilize the Individually Requested State Density Bonus Program, pursuant to Section 
            65915 et seq. of the California Building Code. Under the Individually Requested State 
            Density Bonus Program, the project would request waivers for the Planning Code 
            requirements for height and bulk, rear yard, dwelling unit exposure, and off-street 
            loading. The project would also seek concessions and/or incentives from the usable 
            open space, transparency and fenestration and ground floor height requirements of the 
            Planning Code.
            """,
            zoning_districts=["NCT - mission street neighborhood commercial transit"],
            height_bulk_districts=["40-X", "65-B"],
            special_use_districts=[
                "Mission Alcohol Restrict",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Mission Street Formula Retail Restaurant Subdistrict",
                "Fringe Financial Services RUD",
                "Priority Equity Geographies SUD"
            ]
        ),
        "135": Project(
            file_path="./plans/135_Kissling_plans.pdf",
            address="135 KISSLING ST",           
            description=
            """
            The project proposes a change of use from a warehouse 
            (approximately 13,500 square feet) with an outdoor surface parking lot 
            (5 spaces) to a vehicle storage (approximately 129 vehicles) and automotive repair
            use (approximately 11,753 square feet). No exterior alterations or ground disturbance 
            are proposed.
            """,
            zoning_districts=["RED-MX - residential enclave-mixed"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of the Fringe Financial Services RUD",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Western SoMa",
                "Priority Equity Geographies SUD"
            ]
        ),
        "5214": Project(
            file_path="./plans/5214_Diamnond_Height_plans.pdf",
            address="5214 DIAMOND HEIGHTS BLVD",           
            description="The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested.",
            zoning_districts=["NC-S - neighborhood commercial, shopping center "],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Central Neighborhoods Large Residence ",
                "Family and Senior Housing Opportunity SUD ",
            ]
        ),
        "1918": Project(
            file_path="./plans/1918_Powell_plans.pdf",
            address="1918 POWELL ST",           
            description="Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process.",
            zoning_districts=["RM-2 - residential- mixed, moderate density"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Telegraph Hill-NB Residential",
            ]
        ),
        "107": Project(
            file_path="./plans/107_Franconia_plans.pdf",
            address="107 FRANCONIA STREET",           
            description="Full demolition of the existing single-story, single-family residence and new construction of a three-story, single-family residence with four bedrooms and 3.5 baths. The project also includes an attached one-bedroom ADU at the first level per Planning Code Section 207.2 (State). The project is located on an upslope lot in the Bernal Heights SUD.",
            zoning_districts=["RH-1 - residential- house, one family"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of the Fringe Financial Services RUD",
                "Bernal Heights",
            ]
        ),
        "263": Project(
            file_path="./plans/263_Lee_plans.pdf",
            address="263 LEE AVE",           
            description="Demolition of an existing church and construction of a new three-story, two-unit residential building with one unit on Level 2 and 1 unit on Level three; and the addition of one ADU on the ground floor per Ordinance No. 162-16.",
            zoning_districts=["RH-2 - residential- house, two family"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Oceanview Large Residence",
                "Family and Senior Housing Opportunity SUD",
            ]
        ),
        "400:1": Project(
            file_path="./plans/400_Guerrero_plans_7_12.pdf",
            address="400 GUERRERO ST",           
            description="The Project proposes Lube Bay conversion into C-store. Interior remodel expansion of existing sale area. install new food & beverage equipment. New sales area food cabinet equipment.",
            zoning_districts=["NCT - valencia street neighborhood commercial transit"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of the Fringe Financial Services RUD",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Central Neighborhoods Large Residence",
                "Priority Equity Geographies SUD"
            ]
        ),
        "400:2": Project(
            file_path="./plans/400_Guerrero_plans_10_10.pdf",
            address="400 GUERRERO ST",           
            description="The Project proposes Lube Bay conversion into C-store. Interior remodel expansion of existing sale area. install new food & beverage equipment. New sales area food cabinet equipment.",
            zoning_districts=["NCT - valencia street neighborhood commercial transit"],
            height_bulk_districts=["40-X"],
            special_use_districts=[
                "Within 1/4 Mile of the Fringe Financial Services RUD",
                "Within 1/4 Mile of an Existing Fringe Financial Service",
                "Central Neighborhoods Large Residence",
                "Priority Equity Geographies SUD"
            ]
        )
    }[project_id]

if __name__ == "__main__":
    project_id = "842"  # You can change this to any valid plan_id
    project = get_project(project_id)
    if project:
        print(project.to_string())
    else:
        print(f"Project with ID {project_id} not found.")