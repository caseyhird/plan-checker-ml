import fitz  # PyMuPDF
import math
def extract_text_with_coordinates(pdf_path: str, page_number: int) -> list[dict]:
    # Open the PDF file
    pdf_document = fitz.open(pdf_path)
    text_data = []

    # Loop through each page
    page = pdf_document[page_number]
    
    for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text_data.append({
                        "text": span["text"],
                        "coordinates": span["bbox"],  # x0, y0, x1, y1
                        "page": page_number + 1
                    })
                    
    return text_data


if __name__ == "__main__":
    pdf_path = "./plans/842_California_plans.pdf"
    page_num = 3
    
    text_data = extract_text_with_coordinates(pdf_path, page_num)
    for item in text_data:
        print(f"Page {item['page']}: {item['text']} -> {item['coordinates']}")
