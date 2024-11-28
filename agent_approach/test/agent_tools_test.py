from agent_approach.eval.agent_tools import embedding_search, get_section_contents, view_section_children, view_section_descendants, view_section_path, view_root_section, get_dictionary_definition

def test_embedding_search():
    pass

def test_get_section_contents():
    test_cases = [
        # random test cases
        {"node_id": "124", "expected": "ID: 124\nTitle: BASIC FLOOR AREA RATIO."},
        {"node_id": "128.1.c", "expected": "ID: 128.1.c\nText: Applicability. TDR may be transferred from a Transfer Lot to a Development Lot, subject to the requirements set forth in this Section 128.1."},
        {"node_id": "202.1.b.1", "expected": "ID: 202.1.b.1\nText: Building Standards: This section lists basic Code requirements that are specific to that particular Zoning District and apply to all buildings in that District regardless of the proposed use."},
        {"node_id": "330.3.d", "expected": "ID: 330.3.d\nText: The replacement of any structure, other than a public structure or facility, destroyed by natural disaster. Such replacement structure shall (1) Conform to applicable Building Code, other standards of this Code and zoning requirements, and other applicable Municipal Code, (2) shall be for the same use as the destroyed structure, (3) shall not exceed either the floor area, height, or bulk of the destroyed structure by more than 10 percent, and (4) shall be sited in the same location on the affected property as the destroyed structure;"},
        {"node_id": "ARTICLE.1.2", "expected": "ID: ARTICLE.1.2\nTitle: DIMENSIONS, AREAS, AND OPEN SPACES"},
        # TODO: fix known weird sections
        # {"node_id": "136", "expected": "Text: None\nTable: None"},
        # {"node_id": "138", "expected": "Text: None\nTable: None"},
        # {"node_id": "167", "expected": "Text: None\nTable: None"},
        # {"node_id": "249.19", "expected": "Text: None\nTable: None"},
        # TODO: add tests with tables
        {"node_id": "124.a", "expected": "ID: 124.a\nText: Except as provided in subsections (b), (c), (d), (e), and (l) of this Section 124, the basic Floor Area Ratio limits specified in the Zoning Control Table for the district in which the lot is located, or in Table 124 below, shall apply to each building or development in the districts indicated."},
        {"node_id": "124.table.1", "expected": "ID: 124.table.1\nTitle: TABLE 124\nTable: <scrolltable><div><table><tbody><tr><td><div>TABLE 124BASIC FLOOR AREA RATIO LIMITS</div></td></tr><tr><td><div>District</div></td><td><div>Basic Floor Area Ratio Limit</div></td></tr><tr><td><div>RED, RED-MX</div></td><td><div><div>1.0 to 1</div></div></td></tr><tr><td><div>Pacific</div></td><td><div><div>1.5 to 1</div></div></td></tr><tr><td><div><span>RH-1(D), RH-1, RH-1(S), RH-2, RH-3</span></div></td><td><div><div>\n\t\t\t\t\t\t\t\t\t\t\t\t\t\t1.8 to 1\n\t\t\t\t\t\t\t\t\t\t\t\t\t\t\n\t\t\t\t\t\t\t\t\t\t\t\t\t</div></div></td></tr><tr><td><div><span>RM-1, RM-2</span></div></td></tr><tr><td><div><span>RTO, RTO-M</span></div></td></tr><tr><td><div><span>SPD, NC-1, NCT-1, NC-S</span></div></td></tr><tr><td><div>Haight</div></td></tr><tr><td><div>Inner Clement</div></td></tr><tr><td><div>Inner Sunset</div></td></tr><tr><td><div>North Beach</div></td></tr><tr><td><div>Outer Clement</div></td></tr><tr><td><div>Sacramento</div></td></tr><tr><td><div>24th Street-Noe Valley</div></td></tr><tr><td><div>West Portal</div></td></tr><tr><td><div>NC-2, NCT-2, RCD</div></td><td><div><div>2.5 to 1</div></div></td></tr><tr><td><div>Broadway</div></td></tr><tr><td><div>Folsom Street</div></td></tr><tr><td><div>Glen Park</div></td></tr><tr><td><div>Noriega</div></td></tr><tr><td><div>Ocean Avenue</div></td></tr><tr><td><div>Irving</div></td></tr><tr><td><div>Judah</div></td></tr><tr><td><div>Polk</div></td></tr><tr><td><div>SoMa</div></td></tr><tr><td><div>Taraval</div></td></tr><tr><td><div>24th Street-Mission</div></td></tr><tr><td><div>Upper Fillmore</div></td></tr><tr><td><div>Valencia</div></td></tr><tr><td><div>Castro</div></td><td><div><div>3.0 to 1</div></div></td></tr><tr><td><div>Hayes-Gough</div></td></tr><tr><td><div>Union</div></td></tr><tr><td><div>Upper Market</div></td></tr><tr><td><div><span>RM-3</span></div></td><td><div><div>3.6 to 1</div></div></td></tr><tr><td><div><span>RC-3</span></div></td></tr><tr><td><div><span>C-2</span></div></td></tr><tr><td><div>NC-3, NCT-3</div></td></tr><tr><td><div>Excelsior-Outer Mission</div></td></tr><tr><td><div>Fillmore</div></td></tr><tr><td><div>Mission Street</div></td></tr><tr><td><div><span>RM-4</span></div></td><td><div><div><span>4.8 to 1</span></div></div></td></tr><tr><td><div><span>RC-4</span></div></td></tr><tr><td><div>Chinatown R/NC</div></td><td><div><div>1.0 to 1</div></div></td></tr><tr><td><div>Chinatown VR</div></td><td><div><div>2.0 to 1</div></div></td></tr><tr><td><div>Chinatown CB</div></td><td><div><div>2.8 to 1</div></div></td></tr><tr><td><div>MUG, MUO, MUR, UMU, WMUG, WMUO, SALI in a 40, 45, or 48 foot height district</div></td><td><div><div>3.0 to 1</div></div></td></tr><tr><td><div>MUG, MUO, MUR, UMU, WMUG, WMUO, SALI in a 50, 55, or 58 foot height district</div></td><td><div><div>4.0 to 1</div></div></td></tr><tr><td><div><span>C-3-S</span></div></td><td><div><div>5.0 to 1</div></div></td></tr><tr><td><div>MUG, MUO, MUR, UMU, WMUG, WMUO, SALI in a 65 or 68 foot height district</div></td></tr><tr><td><div><span>M-1, M-2</span></div></td></tr><tr><td><div><span>C-3-O(SD), C-3-R, C-3-G</span></div></td><td><div><div>6.0 to 1</div></div></td></tr><tr><td><div>MUG, MUO, MUR, UMU, WMUG, WMUO, SALI in a 85 foot height district</div></td></tr><tr><td><div>MUG, MUO, MUR, UMU, WMUG, WMUO, in a height district over 85 feet</div></td><td><div><div>7.5 to 1</div></div></td></tr><tr><td><div><span>C-3-O</span></div></td><td><div><div><span>9.0 to 1</span></div></div></td></tr></tbody></table></div></scrolltable>"}]
    for test_case in test_cases:
        node_id = test_case["node_id"]
        result = repr(get_section_contents(node_id))
        if result != repr(test_case["expected"]):
            print(f"Failed test case: {node_id}:\n\tExpected: {test_case['expected']}\n\tGot: {result}\n")

def test_view_section_children():
    test_cases = [
        {
            "node_id": "124",
            "expected": "\n".join(f"{child['node_id']}: {child['title']}" for child in [{'node_id': '124.1', 'title': 'FLOOR AREA RATIO EXCEPTIONS: CHINATOWN.'}] + [{'node_id': f'124.{letter}', 'title': 'No title'} for letter in "abcdefghijkl"] + [{'node_id': f'124.table.1', 'title': 'TABLE 124'}]),
        },
        {
            "node_id": "San Francisco Planning Code",
            "expected": "\n".join(f"{child['node_id']}: {child['title']}" for child in [{'node_id': 'ARTICLE.1', 'title': 'GENERAL ZONING PROVISIONS'}, {'node_id': 'ARTICLE.1.2', 'title': 'DIMENSIONS, AREAS, AND OPEN SPACES'}, {'node_id': 'ARTICLE.1.5', 'title': 'TRANSPORTATION, OFF-STREET PARKING, AND LOADING'}, {'node_id': 'ARTICLE.1.7', 'title': 'COMPLIANCE'}, {'node_id': 'ARTICLE.2', 'title': 'USE DISTRICTS'}, {'node_id': 'ARTICLE.2.5', 'title': 'HEIGHT AND BULK DISTRICTS'}, {'node_id': 'ARTICLE.3', 'title': 'ZONING PROCEDURES'}, {'node_id': 'ARTICLE.3.5', 'title': 'FEES'}]),
        },
        {
            "node_id": "138.1.c.2.A",
            "expected": "\n".join(f"{child['node_id']}: {child['title']}" for child in [{'node_id': '138.1.c.2.A.i', 'title': 'No title'}, {'node_id': '138.1.c.2.A.ii', 'title': 'No title'}]),
        },
        {
            "node_id": "138.1",
            "expected": "\n".join(f"{child['node_id']}: {child['title']}" for child in [{'node_id': f'138.1.{letter}', 'title': 'No title'} for letter in "abcdef"] + [{'node_id': f'138.1.table.1', 'title': 'Table 1: Pedestrian and Streetscape Elements per the Better Streets Plan'}, {'node_id': f'138.1.table.2', 'title': 'Table 2. Recommended Sidewalk Widths by Street Type'}]),
        },
        {
            "node_id": "249.80",
            "expected": "\n".join(f"{child['node_id']}: {child['title']}" for child in [{'node_id': f'249.80.{letter}', 'title': 'No title'} for letter in "abcdefghijklmnop"] + [{'node_id': f'249.80.table.1', 'title': 'Table 249.80-MR1 Land Uses(1)'}]),
        }
    ]
    for test_case in test_cases:
        node_id = test_case["node_id"]
        result = view_section_children(node_id)
        if result != test_case["expected"]:
            print(f"Failed test case: {node_id}:\n\tExpected: {test_case['expected']}\n\tGot: {result}")

def test_view_section_descendants():
    pass

def test_view_section_path():
    pass

def test_view_root_section():
    pass

def test_get_dictionary_definition():
    test_cases = [
        {"term": "Automobile Assembly", "expected": "An Industrial Use that involves the assembly of parts for the purpose of manufacturing automobiles, trucks, buses, or motorcycles. This use is subject to operational and location restrictions outlined in Section 202.2(d) of this Code."},
        {"term": "Cannabis Retail", "expected": "A Retail Sales and Service Use that sells or otherwise provides cannabis and cannabis-related products for adult use, and that may also include the sale or provision of cannabis for medicinal use. A Cannabis Retail establishment may only be operated by the holder of (a) a valid license from the State of California (License Type 10- Retailer, as defined in California Business and Professions Code, Division 10) and (b) a valid permit from the City\u2019s Office of Cannabis. This use is subject to operating and location restrictions set forth in Section 202.2(a)."},
        {"term": "Homeless Shelter", "expected": "A Residential Use defined as living and/or sleeping accommodations without any fee to individuals and families who are homeless, as defined in the Federal Homeless Emergency Assistance and Rapid Transition to Housing (HEARTH) Act of 2009 (S.896), as amended from time to time. Homeless Shelters shall comply with the requirements of the Standards of Care for City Shelters contained in Administrative Code, Chapter 20, Article XIII, including the requirement for operational standards in Section 20.404(d)."},
        {"term": "Floor Area Ratio", "expected": "The ratio of the Gross Floor Area of all the buildings on a lot to the area of the lot. In cases in which portions of the gross floor area of a building project horizontally beyond the lot lines, all such projecting gross floor area shall also be included in determining the floor area ratio."},
    ]
    for test_case in test_cases:
        term = test_case["term"]
        result = get_dictionary_definition(term)
        if result != test_case["expected"]:
            print(f"Failed test case: {term}:\n\tExpected: {test_case['expected']}\n\tGot: {result}")

if __name__ == "__main__":
    print("Testing embedding search...\n")
    test_embedding_search()
    print("Testing get section contents...\n")
    test_get_section_contents()
    print("Testing view section children...\n")
    test_view_section_children()
    print("Testing view section descendants...\n")
    test_view_section_descendants()
    print("Testing view section path...\n")
    test_view_section_path()
    print("Testing view root section...\n")
    test_view_root_section()
    print("Testing get dictionary definition...\n")
    test_get_dictionary_definition()
    
    
"""
TODO in parser
- subsection titles (when available)
  - also can do after parsing if needed
- known weird sections
  - will just need to read them and see
- include figures, images
  - img tags, take out src property
  - think I can grab the title from the preceding div under this section
"""