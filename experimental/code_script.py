from numbers_parser import Document
from models.chat_model import OpenAIChatModel
from concurrent.futures import ThreadPoolExecutor
from agent_approach.preprocess.build_redwood_codes import RedwoodCodesParser

MAX_WORKERS = 10

FILE_PATH = './codes/redwood-city-zoning-code-raw.numbers'

SECTION_SYSTEM_PROMPT = """
You are an AI agent who is part of a system that is interpreting the Redwood City Zoning Code.
The ulitmate goal is to to arrive at a checklist of items that can be used to review zoning regulations for projects submitted for the RH zoning district.
Other agents are reviewing the other sections of the code, and ultimately another agent will review all of your responses to produce the final checklist.

You will be given a single section of the zoning code, and you should:
1) Determine if the section is relevant to the RH zoning district.
2) If it is relevant, extract the relevant information from the section.

You can add as many items as you want to the checklist, but be sure that the items you add are specific.
For example, do not add an item like "The project must provide the required number of parking spaces," instead add an item like "The project must provide 100 parking spaces."

"""

SECTION_USER_PROMPT = """
Here is section {section_title} of the zoning code:
{section_content}
"""

DECISION_SYSTEM_PROMPT = """
You are an AI agent who is part of a system that is interpreting the Redwood City Zoning Code.
The ulitmate goal is to to arrive at a checklist of items that can be used to review zoning regulations for projects submitted for the RH zoning district.
Other agents are reviewing individual sections of the code, and your job is to review all of these responses to produce the final checklist.

You should review all the responses from the other agents, produce a checklist for the RH zoning district in this format:
{
    "title": The title of the item in the checklist,
    "sources": A list of the sections that are relevant to the item in the checklist,
    "content": The specific requirements of the item in the checklist, i.e. what needs to be checked,
    "extraction_questions": A list of questions that would be used to get the relevant information (if any) from the specific project being reviewed
}

An example might be:
{
    "title": "Parking Requirements",
    "sources": ["Section 10.1.1", "Section 10.1.2"],
    "content": "The project must provide 100 parking spaces.",
    "extraction_questions": ["How many parking spaces are there?", "Are there any parking requirements for the project?"]
}

You can add as many items as you want to the checklist, but be sure that the items you add are specific.
For example, do not add an item like "The project must provide the required number of parking spaces," instead add an item like "The project must provide 100 parking spaces."

Make sure you get EVERY ITEM THAT SHOULD BE IN THE CHECKLIST. Your output will be used to actually check projects, so any item you miss will leave a huge gap in our system.

"""

DECISION_USER_PROMPT = """
Here are the responses from the other agents:
{responses}
"""

def run():
    import logging
    import time
    logging.basicConfig(level=logging.INFO, filename=f"code_script_{time.strftime('%Y-%m-%d_%H-%M-%S')}.log")
    
    def parse_sections_graph():
        parser = RedwoodCodesParser(FILE_PATH)
        parser.parse()
        graph = parser.graph
        
        children = []
        for child in graph.successors("Redwood City Zoning Code"):
            content = graph.nodes[child].get("text", "")
            for sub_child in graph.successors(child):
                sub_title = graph.nodes[sub_child].get("title", "")
                sub_content = graph.nodes[sub_child].get("text", "")
                content += "\n" + sub_title + "\n" + sub_content
            children.append({
                "title": child + " " + graph.nodes[child].get("title", ""),
                "content": content,
            })
        return children
        
    articles = parse_sections_graph()
    
    def check_article(article: dict) -> str:
        print(f"Checking article: {article['title']}")
        chat_model = OpenAIChatModel(system_prompt=SECTION_SYSTEM_PROMPT)
        response = chat_model.get_str_response(SECTION_USER_PROMPT.format(section_title=article["title"], section_content=article["content"]))
        print(f"Finished checking article: {article['title']}")
        return article["title"], response

    def check_decision(section_results_str: str) -> str:
        chat_model = OpenAIChatModel(system_prompt=DECISION_SYSTEM_PROMPT)
        response = chat_model.get_str_response(DECISION_USER_PROMPT.format(responses=section_results_str))
        return response

    section_results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = []
        for article in articles:
            futures.append(executor.submit(check_article, article))

        for future in futures:
            section_title, response = future.result()
            section_results.append({
                "title": section_title,
                "response": response,
            })

    section_results_str = ""
    for result in section_results:
        section_results_str += f"Section: {result['title']}\nResult: {result['response']}\n\n"

    decision_result = check_decision(section_results_str)
    logging.info(f"Decision result: {decision_result}")
    print(decision_result)

if __name__ == "__main__":
    run()
