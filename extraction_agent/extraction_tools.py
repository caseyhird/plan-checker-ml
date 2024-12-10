from typing import Callable
from pydantic import BaseModel
import fitz
from extraction_agent.pdf_png_converter import ImageInfo

class TextElement(BaseModel):
    text: str
    bounding_box: tuple[float, float, float, float]
    page: int

class ExtractionTools:

    def __init__(self, pdf_path: str, page_num: int, image_info: ImageInfo):
        self.pdf_path = pdf_path
        self.page_num = page_num
        self.image_info = image_info
        self.text_elements = None
    
    def get_tools(self) -> list[Callable]:
        return [
            {
                "name": "get_all_text",
                "description": "Use PDF extraction tools to get the text and the location for each text block in the original PDF page.",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                },
            },
            {
                "name": "get_text_in_bounding_box",
                "description": "Get the text in the given bounding box. Uses the text and coordinates from the get_all_text tool.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "bounding_box": {
                            "type": "array",
                            "description": "An array containing the x0, y0, x1, y1 coordinates of the bounding box.",
                            "items": {
                                "type": "number"
                            }
                        },
                    },
                    "required": ["bounding_box"]
                },
            },
            {
                "name": "final_answer",
                "description": "Used to return the final answer to the user.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "answer": {
                            "type": "string",
                            "description": "The final answer to the user."
                        }
                    },
                    "required": ["answer"]
                },
            }
        ]
        
    def _format_text_elements(self, text_elements: list[TextElement]) -> str:
        return "\n".join([f"{element.text} at {'(' + ", ".join([f'{v:.2f}' for v in element.bounding_box]) + ')'}" for element in text_elements])
        
    def get_all_text(self) -> str:
        if self.text_elements is not None:
            return self.text_elements
        
        def pdf_to_image_coords(bbox: list[float]) -> tuple[int, int, int, int]:
            x0, y0, x1, y1 = bbox
            img_height = self.image_info.height
            with fitz.open(self.pdf_path) as pdf_document:
                page = pdf_document[self.page_num]
                rotation = page.rotation
                
                if rotation == 0:
                    img_x0 = int(x0 * self.image_info.dpi_ratio)
                    img_y0 = int(img_height - y1 * self.image_info.dpi_ratio)
                    img_x1 = int(x1 * self.image_info.dpi_ratio)
                    img_y1 = int(img_height - y0 * self.image_info.dpi_ratio)
                elif rotation == 90:
                    img_x0 = int(img_height - y1 * self.image_info.dpi_ratio)
                    img_y0 = int(x0 * self.image_info.dpi_ratio)
                    img_x1 = int(img_height - y0 * self.image_info.dpi_ratio)
                    img_y1 = int(x1 * self.image_info.dpi_ratio)
                elif rotation == 180:
                    img_x0 = int(img_height - x1 * self.image_info.dpi_ratio)
                    img_y0 = int(img_height - y1 * self.image_info.dpi_ratio)
                    img_x1 = int(img_height - x0 * self.image_info.dpi_ratio)
                    img_y1 = int(img_height - y0 * self.image_info.dpi_ratio)
                elif rotation == 270:
                    img_x0 = int(y0 * self.image_info.dpi_ratio)
                    img_y0 = int(img_height - x1 * self.image_info.dpi_ratio)
                    img_x1 = int(y1 * self.image_info.dpi_ratio)
                    img_y1 = int(img_height - x0 * self.image_info.dpi_ratio)


            return img_x0, img_y0, img_x1, img_y1
        
        pdf_document = fitz.open(self.pdf_path)
        text_data = []

        # Loop through each page
        page = pdf_document[self.page_num]
        
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text_data.append(TextElement(
                        text=span["text"],
                        bounding_box=pdf_to_image_coords(span["bbox"]),  # x0, y0, x1, y1
                        page=self.page_num + 1
                    ))
          
        self.text_elements = text_data
        return self._format_text_elements(text_data)
    
    def get_text_in_bounding_box(
        self, 
        bounding_box: list[float],
    ) -> str:
        if self.text_elements is None:
            self.get_all_text()
        
        def boxes_intersect(box1: list[float], box2: list[float]) -> bool:
            """Check if two bounding boxes intersect."""
            x0_1, y0_1, x1_1, y1_1 = box1
            x0_2, y0_2, x1_2, y1_2 = box2
            x_min1, y_min1 = min(x0_1, x1_1), min(y0_1, y1_1)
            x_max1, y_max1 = max(x0_1, x1_1), max(y0_1, y1_1)

            x_min2, y_min2 = min(x0_2, x1_2), min(y0_2, y1_2)
            x_max2, y_max2 = max(x0_2, x1_2), max(y0_2, y1_2)

            return not (x_max1 < x_min2 or x_max2 < x_min1 or y_max1 < y_min2 or y_max2 < y_min1)

        text_in_bounding_box = [
            element for element in self.text_elements
            if boxes_intersect(bounding_box, element.bounding_box)
        ]
        
        return self._format_text_elements(text_in_bounding_box)

        
    def final_answer(self, answer: str) -> str:
        return answer
