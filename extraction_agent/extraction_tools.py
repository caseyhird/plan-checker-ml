from typing import Callable
from google.cloud.vision import EntityAnnotation
from extraction_agent.ocr import OCR
import math
from heapq import nsmallest
    
# TODO: should think about preprocessing for these tools.
# e.g. could run ocr one time when the plans are uploaded and save the results
# then just use those results for the rest of the tools.

class ExtractionTools:

    def __init__(self, pdf_path: str, page_num: int, mock_ocr_results: list[EntityAnnotation] = None):
        self.pdf_path = pdf_path
        self.page_num = page_num
        self.ocr_results = mock_ocr_results
    
    def get_tools(self) -> list[Callable]:
        """
        {
                "name": "get_text_at_coordinates",
                "description": "Get the text nearest to the given coordinates.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "coordinates": {
                            "type": "array",
                            "description": "A list of tuples, where each tuple contains the x and y coordinates.",
                            "items": {
                                "type": "array",
                                "items": {"type": "number"}
                            }
                        },
                        "nearest_n": {
                            "type": "number",
                            "description": "The number of nearest results to return. Defaults to 1."
                        }
                    },
                    "required": ["coordinates"]
                },
            },
        """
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
                            "description": "A list of tuples, where each tuple contains the x and y coordinates of the bounding box.",
                            "items": {
                                "type": "array",
                                "items": {"type": "number"}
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
    
    def final_answer(self, answer: str) -> str:
        return answer
    
    def get_all_text(self) -> str:
        """
        Use an OCR tool to extract text from an image.
        Returns:
            The extracted text. Returns a list of tuples, where each tuple contains the bounding box coordinates and the text.
        """
        if self.ocr_results is None:
            self.ocr_results = OCR().get_text_elements(self.base64_image)
        return "\n".join([f"{element.description} at {[f'({vertex.x}, {vertex.y})' for vertex in element.bounding_poly.vertices]}" for element in self.ocr_results])
    
    
    def get_text_at_coordinates(self, coordinates: list[tuple[int, int]], nearest_n: int = 1) -> str:
        """
        Get the text nearest to the given coordinates.
        Args:
            coordinates: A list of tuples, where each tuple contains the x and y coordinates.
            nearest_n: The number of nearest results to return. Defaults to 1.
        Returns:
            The text nearest to the given coordinates. For each pair of coordinates, return the nearest n blocks of text found by the OCR.
        """
        if self.ocr_results is None:
            self.get_all_text()

        results = []
        
        for coord in coordinates:
            x, y = coord
            distances = []

            # Calculate distances to all OCR result vertices
            for result in self.ocr_results:
                if not result.bounding_poly.vertices or not hasattr(result, "description"):
                    continue

                # Compute the center of the vertices' bounding box
                xs = [vertex.x for vertex in result.bounding_poly.vertices]
                ys = [vertex.y for vertex in result.bounding_poly.vertices]
                center_x = sum(xs) / len(xs)
                center_y = sum(ys) / len(ys)

                # Compute Euclidean distance
                distance = math.sqrt((center_x - x) ** 2 + (center_y - y) ** 2)
                distances.append([distance, result.description, center_x, center_y])
            
            # Get the n nearest results
            nearest_results = [result for result in nsmallest(nearest_n, distances, key=lambda x: x[0])]
            results.append(f"Coordinates: {coord}\nNearest:\n" + "\n".join(f"Text: {result[1]}, Centered at: ({result[2]}, {result[3]})" for result in nearest_results))
        
        return "\n".join(results)
