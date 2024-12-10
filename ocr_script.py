from extraction_agent.pdf_png_converter import PDFPNGConverter
from extraction_agent.ocr import OCR
import json

if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    plans_file_path = "./plans/5214_Diamond_Height_plans.pdf"
    plans_page_num = 5
    base64_image = PDFPNGConverter().convert(plans_file_path, plans_page_num)
    base64_image = f"data:image/png;base64,{base64_image}"

    
    ocr = OCR()
    ocr_results = ocr.get_text_elements(base64_image)
    serialized_ocr_results = [{"description": ocr_result.description, "vertices": [{"x": vertex.x, "y": vertex.y} for vertex in ocr_result.bounding_poly.vertices]} for ocr_result in ocr_results]
    with open("./ocr_results/new_results.json", "w") as f:
        json.dump(serialized_ocr_results, f)