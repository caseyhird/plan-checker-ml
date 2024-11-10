APPLICABILITY_PROMPT = """
A previous step taken by an LLM pre-processed section {code_section} of the SF planning code. This step identified the following criteria for determining when this section is applicable to some proposed project in SF:
{criteria}

Here is a summary of a proposed project:
{project_summary}

Does section this code section apply to this project? Respond in this json format:
{applicability_json_example}
“applicable” is “true” if section {code_section} applies to the given project and “false” otherwise.
“is_waived” is “true” if the section {code_section} is being waived for this project and “false” otherwise.
“explanation” is a brief (<100 words) reasoning for that decision

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

APPLICABILITY_JSON_EXAMPLE = """
{
“applicable”: bool,
“is_waived” bool,
“explanation”: str
}
"""

REQUIREMENT_PROMPT = """
A previous step taken by an LLM pre-processed section {code_section} of the SF planning code. This step identified the following list of requirements that must be met by projects, and for each requirement the conditions that determine whether this requirement applies to a given project:

{list_of_requirements}

Here is a summary of a proposed project:

{project_summary}

{project_files_message}

For each requirement (1) determine whether this requirement must be met by the project, (2) determine whether the requirement is met, not met, or whether more information is needed, (3) and explain your decision.

Respond by taking the above json requirements list, and for each requirement adding a few fields so the resturn value is a list of json objects that match this format:
{requirement_json_example}

“applies” is true if this requirement applies to the project, and false otherwise.
“complies” is true if the project meets this requirement, false if the project violates this requirement, and null if this requirement does not comply or if there is not sufficient information
“reason” is a brief (<100 words) explanation of this decision.

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

REQUIREMENT_JSON_EXAMPLE = """
[
{
“requirement”: str,
“source”: str,
“applies”: bool,
“complies”: ?bool,
“reason”: str
}
]
"""