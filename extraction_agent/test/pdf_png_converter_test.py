from extraction_agent.pdf_png_converter import PDFPNGConverter
import base64

if __name__ == "__main__":
    pdf_path = "./plans/5214_Diamond_Height_plans.pdf"
    out_file_prefix = "extraction_agent/test/output/"
    page_num = 5
    steps = (4, 3)
    overlap = 0.5
    dpi = 300
    
    pdf_png_converter = PDFPNGConverter()
    page_info = pdf_png_converter.convert(pdf_path, page_num, steps)
    # save each image to a file
    for i, row in enumerate(page_info.image_info):
        for j, image_info in enumerate(row):
            image_data = base64.b64decode(image_info.base64)
            with open(f"{out_file_prefix}image_{i}_{j}.png", "wb") as f:
                f.write(image_data)


