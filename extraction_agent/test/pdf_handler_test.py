from extraction_agent.pdf_handler import PDFHandler
import base64

def test_sliding_window_with_single_bounding_box(pdf_path: str, page_num: int, steps: tuple[int, int], overlap: float, dpi_ratio: float, out_file_prefix: str):
    pdf_png_converter = PDFHandler(pdf_path, page_num)

    pil_image = pdf_png_converter._to_png_pil_image(pdf_path, page_num, dpi_ratio)
    window_pieces = pdf_png_converter._sliding_window_with_single_bounding_box(pil_image, steps, overlap)

    for y, row in enumerate(window_pieces):
        for x, piece in enumerate(row):
            piece.save(f"{out_file_prefix}piece_x{x}_y{y}.png")
            
def test_get_text_elements(pdf_path: str, page_num: int):
    pdf_png_converter = PDFHandler(pdf_path, page_num)

    text_elements = pdf_png_converter.get_text_elements()
    for text_element in text_elements:
        print(f"\"{text_element.text}\" --> {text_element.bounding_box}")

if __name__ == "__main__":
    pdf_path = "./plans/1918_Powell_plans.pdf"
    out_file_prefix = "extraction_agent/test/output/"
    page_num = 11
    steps = (4, 3)
    overlap = 0.5
    dpi = 300
        
    dpi_ratio = dpi / 72
    
    test_get_text_elements(pdf_path, page_num)


