from extraction_agent.plans_retriever import PlansRetriever
from extraction_agent.extraction_agent import ExtractionAgent
from google.cloud.vision import EntityAnnotation, BoundingPoly, Vertex
import json

def load_ocr_results(file_path: str) -> list[EntityAnnotation]:
    with open(file_path, "r") as f:
        ocr_results = json.load(f)
    results = []
    for result in ocr_results:
        vertices = [Vertex(**vertex) for vertex in result["vertices"]]
        bounding_poly = BoundingPoly(vertices=vertices)
        results.append(EntityAnnotation(bounding_poly=bounding_poly, description=result["description"]))
    return results

if __name__ == "__main__":
    plans_file_path = "./plans/5214_Diamond_Height_plans.pdf"
    plans_page_num = 5
    ocr_results_file_path = "./ocr_results/5214_pg5_ocr.json"
    question = "Describe each sign shown in these plans, including the location and dimensions of the sign."
    
    mock_ocr_results = load_ocr_results(ocr_results_file_path)
    retriever = PlansRetriever(plans_file_path)
    agent = ExtractionAgent(retriever, plans_page_num, mock_ocr_results)
    agent.answer_question(question)