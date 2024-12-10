from PIL import Image, ImageDraw
from extraction_agent.extraction_tools import ExtractionTools
from extraction_agent.pdf_png_converter import PDFPNGConverter
import base64
from io import BytesIO

def draw_bounding_boxes(base64_image, bounding_boxes, output_path):
    image_data = base64.b64decode(base64_image)
    image = Image.open(BytesIO(image_data))
    draw = ImageDraw.Draw(image)
    for bbox in bounding_boxes:
        draw.rectangle(bbox, outline="red", width=2)
    image.save(output_path)

if __name__ == "__main__":
    pdf_path = "./plans/5214_Diamond_Height_plans.pdf"
    page_num = 5
    
    image_info = PDFPNGConverter().convert(pdf_path, page_num)
    tools = ExtractionTools(pdf_path, page_num, image_info)
    tools.get_all_text()
    # bounding_boxes = [e.bounding_box for e in tools.text_elements]
    
    for e in tools.text_elements:
        print(f"{e.text} --> {e.bounding_box}")
    # draw_bounding_boxes(image_info.base64, bounding_boxes, "output.png")
