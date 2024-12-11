from extraction_agent.pdf_png_converter import PDFPNGConverter
import base64

if __name__ == "__main__":
    pdf_path = "./plans/60_Carmelita_plans.pdf"
    out_file_prefix = "extraction_agent/test/output/"
    page_num = 1
    steps = (4, 3)
    overlap = 0.5
    dpi = 300
    
    pdf_png_converter = PDFPNGConverter()
    
    dpi_ratio = dpi / 72
    pil_image = pdf_png_converter._to_png_pil_image(pdf_path, page_num, dpi_ratio)
    window_pieces = pdf_png_converter._sliding_window_with_single_bounding_box(pil_image, steps, overlap)

    for y, row in enumerate(window_pieces):
        for x, piece in enumerate(row):
            piece.save(f"{out_file_prefix}piece_x{x}_y{y}.png")

    
    """ page_info = pdf_png_converter.convert(pdf_path, page_num, steps)
    # save each image to a file
    for i, row in enumerate(page_info.image_info):
        for j, image_info in enumerate(row):
            image_data = base64.b64decode(image_info.base64)
            with open(f"{out_file_prefix}image_{i}_{j}.png", "wb") as f:
                f.write(image_data) """


