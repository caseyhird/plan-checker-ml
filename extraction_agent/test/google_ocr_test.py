from extraction_agent.extraction_tools import ExtractionTools
from extraction_agent.pdf_png_converter import PDFPNGConverter

def test_google_ocr(base64_image: str):
    tools = ExtractionTools(base64_image=base64_image)
    print(f"Tool response: {tools.get_all_text()}")
    
    
if __name__ == "__main__":    
    base64_image = PDFPNGConverter().convert("./plans/842_California_plans.pdf", 3)
    print(f"Got base64 image of length: {len(base64_image)}")
    test_google_ocr(base64_image)