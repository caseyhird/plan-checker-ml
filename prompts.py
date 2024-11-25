RETRIEVAL_PROMPT = """
Here is a description of a proposed construction project in San Francisco:
{project_summary}

Here is a question we want to answer about this project:
{question}
"""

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

COT_PROMPT = """
You are an expert in architectural plans and planning codes.
You are working in a team that is trying to determine whether a proposed project is compliant with this question:
{question}

A previous step taken by an LLM teammate pre-processed the SF planning code into a Graph, and then used the current project and the current compliance question to search this graph for relevant information.
Here is the context retrieved from the graph:
{retrieved_context}

Here is a summary of a proposed project:
{project_summary}

The architectural plans for this proposed project can be found in the attached file:
{file_id}

Follow the following steps to evaluate the project:
1. Read the context retrieved from the graph carefully, and understand what requirements it places on the project.
2. Understand the project and what requirements from the planning code are relevant to it.
3. For each applicable requirement:
    a. Determine what project information is needed to evaluate compliance with the requirement.
    b. Extract this information (if able) from the project summary and plans.
    c. Evaluate the project against the requirement.

"""

REQUIREMENT_JSON_EXAMPLE = """
[
    {
        "comment": str,
        "applies": bool,
        "complies": ?bool,
        "recommendation": str,
        "summary": str,
        "code_source": ?str,
        "project_source": ?str,
        "page_number": ?int
    }
]
"""

FORMAT_PROMPT=f"""
Take the results above and collect them into a list of json objects that match this format:
{REQUIREMENT_JSON_EXAMPLE}

"comment" is a detailed comment (no more than 200 words) that you as a reviewer would like to leave on these project plans.
“applies” is true if this requirement applies to the project, and false otherwise.
“complies” (optional) is true if the project meets this requirement, false if the project violates this requirement, and null if this requirement does not comply or if there is not sufficient information
"recommendation" (optional) (no more than 200 words) is what you recommend the project team do to address this requirement (this is not necessary if the project complies with the requirement).
"summary" is a brief (~30 characters) summary of this comment that can be used in a UI.
"code_source" (optional) is the source of the requirement, i.e. a selection from the planning codes
"project_source" (optional) is the source information from the project that was used to evaluate this requirement
"page_number" (optional) is the page number in the architectural plans where this requirement is found

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

CHAT_CONTEXT_RETRIEVER_PROMPT = """
Here is a question we want to answer about this project:
{question}
"""

CHAT_CONTEXT_PROMPT = """
I want to help this user with this project:
{project_summary}

Here is some context retrieved from the SF Planning Code knowledge graph that might be helpful. I'll use this to answer your question if it seems relevant:
{context}
"""

BOOL_FORMAT_PROMPT = """
Respond with **exactly** one character: "Y" if the answer is yes, and "N" if the answer is no.
This is going to be parsed as a boolean value, so make sure your response is exactly one of these characters.
"""

BOOL_WITH_EXPLANATION_FORMAT_PROMPT = """
Respond with the following json format:
{BOOL_WITH_EXPLANATION_JSON_EXAMPLE}

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

BOOL_WITH_EXPLANATION_JSON_EXAMPLE = """
{
    "answer": "Y" or "N",
    "explanation": str
}
"""

VALUE_FORMAT_PROMPT = """
Respond with the following json format:
{
    "value": str
}
Where "value" is the value that was requested. If this value is not present, set value to "null".

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.
"""

COMMERCIAL_TO_RESIDENTIAL_ADAPTIVE_REUSE_PROMPT = """
Here is a project being built in SF:
{project_summary}

Here is this property's existing use:
{existing_use}

Is this a "Commercial to Residential Adaptive Reuse" project?

"""

IS_HISTORIC_PROMPT = """
Here is a project being built in SF:
{project_summary}

Is this a "Historic" project that does *not* include a new addition to a historic building?
"""

IS_CONVERSION_FROM_NONCONFORMING_TO_PERMITTED_RESIDENTIAL_PROMPT = """
Here is a project being built in SF:
{project_summary}

Is this project a "Conversion of Non-conforming Use to Residential Use"?
"""

IS_ADU_PROMPT = """
Here is a project being built in SF:
{project_summary}

Is this an "Accessory Dwelling Unit" project?
"""

IS_DWELLING_UNIT_PROMPT = """
Here is a project being built in SF:
{project_summary}

Here is the definition of a "Dwelling Unit":
{dwelling_unit_definition}

Is this a "Dwelling Unit" project?
"""

IS_GROUP_HOUSING_PROMPT = """
Here is a project being built in SF:
{project_summary}

Here is the definition of "Group Housing":
{group_housing_definition}

Is this a "Group Housing" project?
"""