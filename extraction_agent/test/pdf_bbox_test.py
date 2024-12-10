from extraction_agent.extraction_tools import ExtractionTools

if __name__ == "__main__":
    pdf_path = "./plans/842_California_plans.pdf"
    page_num = 3
    
    tools = ExtractionTools(pdf_path, page_num)
    # print(tools.get_all_text())
    print(tools.get_text_in_bounding_box([500, 970, 1001, 975]))
