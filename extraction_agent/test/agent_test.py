from extraction_agent.extraction_agent import ExtractionAgent

if __name__ == "__main__":
    plans_file_path = "./plans/5214_Diamond_Height_plans.pdf"
    plans_page_num = 5
    ocr_results_file_path = "./ocr_results/5214_pg5_ocr.json"
    question = "Describe each sign shown in these plans, including the location and dimensions of the sign."
    
    agent = ExtractionAgent(plans_file_path, plans_page_num)
    agent.answer_question(question)