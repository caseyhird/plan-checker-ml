from numbers_parser import Document
from models.chat_model import OpenAIChatModel
from concurrent.futures import ThreadPoolExecutor
from agent_approach.preprocess.build_redwood_codes import RedwoodCodesParser

MAX_WORKERS = 10

FILE_PATH = './codes/redwood-city-zoning-code-raw.numbers'

CREATE_TREES_SYSTEM_PROMPT = """
You are an AI agent who is part of a system that is interpreting the Redwood City Zoning Code.
The ultimate goal is to to convert this code to a set of decision trees that can be used to check that a proposed project is compliant with the zoning code.

When checking that a proposed project is compliant with the zoning code, you will read through the decision trees you are creating now, and you will have an assistant who does not have architectural knowledge, but does have access to the plans for the proposed project.
You should design this tree so that each leaf node has a final decision about whether a given requirement is met, each non-leaf node has a question that you can ask your assistant, and each edge corresponds to a decision that you can make based on the answer to the question and takes you to the next node.

You are reviewing only one section, so you may find that to complete the decision tree you need to refer to other sections, or other external sources.
When this happens, DO NOT MAKE UP ANYTHING. Instead you can create a "todo" node which we will fill later.

Convert the following section of the zoning code to a decision tree in the following format:
{
    "nodes": [
        {
            "id": The id of the node,
            "type": "decision" | "question" | "todo",
            "source": The source from the zoning code, i.e. "Section 10.1.1",
            "content": For a decision node the decision about a requirement, for a question node the question to ask the assistant, for a todo node the section or external source you need to refer to,
        }
    ],
    "edges": [
        {
            "parent_node_id": The id of the parent node,
            "child_node_id": The id of the child node,
            "condition": The answer to the parent node's question that would result in going to the child node,
        }
    ]
}

"""

CREATE_TREES_USER_PROMPT = """
Here is section {section_title} of the zoning code:
{section_content}

Create a decision tree for the {zoning_district} zoning district.
"""

FORMAT_USER_PROMPT = """
Take the decision tree you created and write it as mermaid code.

"""

MERGE_TREES_SYSTEM_PROMPT = """
TODO
"""

MERGE_TREES_USER_PROMPT = """
Here are the trees:
{trees}
"""

def main():
    parser = RedwoodCodesParser(FILE_PATH)
    parser.parse()
    graph = parser.graph

    article_5_node_id = "ARTICLE.5"
    zoning_district = "RH"
    for child_id in list(graph.successors(article_5_node_id))[2:5]:
        child_node = graph.nodes[child_id]
        section_title = child_id + " " + child_node.get("title", "")
        section_content = child_node.get("text", "")
        print(f"Checking section: {section_title}")
        chat_model = OpenAIChatModel(model="gpt-4o", system_prompt=CREATE_TREES_SYSTEM_PROMPT)
        chat_model.get_str_response(CREATE_TREES_USER_PROMPT.format(section_title=section_title, section_content=section_content, zoning_district=zoning_district))
        response = chat_model.get_str_response(FORMAT_USER_PROMPT)
        print(response)
        print("--------------------------------")

if __name__ == "__main__":
    main()
