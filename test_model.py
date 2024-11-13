PROMPT = """
Here is a section from the SF planning code:

{section_text}

Here is a summary of a proposed project:

{project_summary}

The attached file is the architectural plans for the project. Use this file to answer the given questions about the project.

Look through this section of the code, and for each part of it specify:
1) Whether this part of this section of the code applies to the given project,
2) If necessary, whether the project meets this part of the code,
3) An explanation for your decision.

Give your resopnse in the following JSON format:

{JSON_EXAMPLE}

“applies” is true if this part of the code applies to the project, and false otherwise.
“complies” is true if the project meets this part of the code, false if the project violates this part of the code, and null if this part of the code does not comply or if there is not sufficient information
“reason” is a brief (<100 words) explanation of this decision.
"source" is the page and/or quote from the architectural plans that supports this decision.

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

JSON_EXAMPLE = """
{
    “part”: str,
    “applies”: bool,
    “complies”: ?bool,
    “reason”: str,
    "source": str
}
"""

from chat_model import ChatModel
from parse_codes_script import CodesHTMLParser
import sys
from test_projects_data import get_project

project_number = sys.argv[1]
project_summary = get_project(project_number).to_string()
print(f"Found project {project_number}")
section_number = str(sys.argv[2])
parser = CodesHTMLParser()  
section_text = "\n".join(parser.get_section(section_number))
# section_text = """
# (14)   Steps of any type not more than three feet above grade, and uncovered stairways and landings not extending higher than the floor level of the adjacent first floor of occupancy above the ground story, and, in the case of yards and usable open space, extending no more than six feet into the required open area for any portion that is more than three feet above grade, provided that all such stairways and landings shall occupy no more than 2/3 the buildable width of the lot along a front or rear building wall, 2/3 the buildable length of a street side building wall, or 1/3 the length of all open areas along the buildable length of an interior side lot line;
# (15)   Railings no more than three feet six inches in height above any permitted step, stairway, landing, fire escape, deck, porch or balcony, or above the surface of any other structure permitted in the required open area.
# """
print(f"Got section {section_number}")
#print(section_text)
#raise Exception("Stop here")
chat_model = ChatModel()
chat_model.upload_file("./plans/1918_Powell_plans.pdf")
print("Uploaded file")

prompt_filled = PROMPT.format(section_text=section_text, project_summary=project_summary, JSON_EXAMPLE=JSON_EXAMPLE)
response = chat_model.get_str_response(prompt_filled)
print("Response:")
print(response)
