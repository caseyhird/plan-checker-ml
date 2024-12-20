import pymupdf
import base64
from io import BytesIO
from pydantic import BaseModel
from PIL import Image, ImageDraw
from typing import Optional
import fitz
import requests

DEFAULT_PDF_DPI = 72
DEFAULT_PNG_DPI = 300

MAX_IMAGE_DIMENSION = 8000

class ImageInfo(BaseModel):
    base64: str
    width: int
    height: int
    bounding_box: tuple[int, int, int, int]
    
    def get_summary(self) -> str:
        return f"Width: {self.width}, Height: {self.height}"
    
class TextElement(BaseModel):
    text: str
    bounding_box: tuple[int, int, int, int]
    
class PDFPage:
    def __init__(self, pdf_path: str, page_num: int, overlap: float = 0.5, dpi: int = DEFAULT_PNG_DPI, steps: tuple[int, int] = (4, 3)):
        self.pdf_path = pdf_path
        self.page_num = page_num
        self.overlap = overlap
        self.dpi_ratio = dpi / DEFAULT_PDF_DPI
        self.steps = steps
        
        self.base_image_info: Optional[ImageInfo] = None
        self.split_image_info: Optional[list[list[ImageInfo]]] = None
        self.text_elements: Optional[list[TextElement]] = None
        
    def _fetch_pdf_bytes(self, pdf_path: str) -> bytes:
        if pdf_path.startswith("http://") or pdf_path.startswith("https://"):
            response = requests.get(pdf_path)
            response.raise_for_status()
            return response.content
        else:
            with open(pdf_path, "rb") as f:
                return f.read()
        
    def get_page_image_info(self) -> ImageInfo:
        if self.base_image_info is None:
            self.base_image_info = self._to_image_info(self._to_png_pil_image(self.pdf_path, self.page_num, self.dpi_ratio), (0, 0, 0, 0))
        return self.base_image_info
    
    def get_split_image_info(self) -> list[list[ImageInfo]]:
        if self.split_image_info is None:
            self.split_image_info = self._sliding_window_with_steps(self.get_page_image_info(), self.steps, self.overlap)
        return self.split_image_info
        
    def _to_image_info(self, image: Image.Image, bounding_box: tuple[int, int, int, int]) -> ImageInfo:
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        base64_string = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return ImageInfo(base64=base64_string, width=image.width, height=image.height, bounding_box=bounding_box)

        
    def _to_png_pil_image(self, pdf_path: str, page_num: int, dpi_ratio: float) -> Image.Image:
        pdf_bytes = self._fetch_pdf_bytes(pdf_path)
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as pdf_file:
            page = pdf_file[page_num]
            
            # Calculate initial dimensions
            width = int(page.rect.width * dpi_ratio)
            height = int(page.rect.height * dpi_ratio)
            
            # Adjust dpi_ratio if dimensions exceed 8000 pixels
            if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
                # Calculate the scaling factor
                scale_factor = min(MAX_IMAGE_DIMENSION / width, MAX_IMAGE_DIMENSION / height)
                dpi_ratio *= scale_factor
                
                # Recalculate dimensions
                width = int(page.rect.width * dpi_ratio)
                height = int(page.rect.height * dpi_ratio)
            
            # Generate the pixmap with the adjusted dpi_ratio
            pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi_ratio, dpi_ratio))
            
            buffer = BytesIO()
            pix.pil_save(buffer, format='PNG')
            
            buffer.seek(0)
            return Image.open(buffer)

    def _sliding_window_with_steps(
        self,
        image_info: ImageInfo, 
        steps: tuple[int, int], 
        overlap: float
    ) -> list[list[ImageInfo]]:
        """
        Breaks an image into smaller pieces using a sliding window, where the number of steps
        in both x and y directions and the overlap are provided, and the window size is derived.

        Args:
            image (Image.Image): The input image to be divided.
            steps (Tuple[int, int]): The number of steps in the x and y directions (steps_x, steps_y).
            overlap (float): The overlap fraction between 0 and 1 for the sliding window.

        Returns:
            List[List[Image.Image]]: A 2D matrix of cropped images corresponding to the sliding window pieces.
        """
        if not (0 <= overlap < 1):
            raise ValueError("Overlap must be between 0 (no overlap) and 1 (complete overlap).")

        steps_x, steps_y = steps
        step_size_x, step_size_y = float(steps_x), float(steps_y)

        # Get the dimensions of the original image
        image = Image.open(BytesIO(base64.b64decode(image_info.base64)))
        img_width, img_height = image.size

        # Calculate the window size based on the number of steps and overlap
        window_width = int(img_width / float(steps_x - steps_x*overlap + overlap))
        window_height = int(img_height / float(steps_y - steps_y*overlap + overlap))
        
        # Calculate the step sizes based on the window size and overlap
        step_size_x = int(window_width * (1 - overlap))
        step_size_y = int(window_height * (1 - overlap))
        
        # Create a 2D list to store the cropped image pieces
        window_pieces = []

        # Iterate over the image using the sliding window
        for y in range(0, img_height - window_height + 1, step_size_y):
            row_pieces = []
            for x in range(0, img_width - window_width + 1, step_size_x):
                # Crop the window from the image
                box = (x, y, x + window_width, y + window_height)
                window_piece = self._to_image_info(image.crop(box), box)
                row_pieces.append(window_piece)
            window_pieces.append(row_pieces)

        # Handle the case where the last windows may not align perfectly
        if (img_width - window_width) % step_size_x != 0:
            for row_idx, y in enumerate(range(0, img_height - window_height + 1, step_size_y)):
                box = (img_width - window_width, y, img_width, y + window_height)
                window_pieces[row_idx].append(self._to_image_info(image.crop(box), box))
        if (img_height - window_height) % step_size_y != 0:
            row_pieces = []
            for x in range(0, img_width - window_width + 1, step_size_x):
                box = (x, img_height - window_height, x + window_width, img_height)
                row_pieces.append(self._to_image_info(image.crop(box), box))
            window_pieces.append(row_pieces)
        if (img_width - window_width) % step_size_x != 0 and (img_height - window_height) % step_size_y != 0:
            box = (img_width - window_width, img_height - window_height, img_width, img_height)
            window_pieces[-1].append(self._to_image_info(image.crop(box), box))

        return window_pieces

    def _sliding_window_with_single_bounding_box(
        self,
        image: Image.Image, 
        steps: tuple[int, int], 
        overlap: float
    ) -> list[list[Image.Image]]:
        """
        Creates a 2D list of images, where each image is the original with a single red bounding box.

        Args:
            image (Image.Image): The input image to be analyzed.
            steps (Tuple[int, int]): The number of steps in the x and y directions (steps_x, steps_y).
            overlap (float): The overlap fraction between 0 and 1 for the sliding window.

        Returns:
            List[List[Image.Image]]: A 2D matrix of images, each with a single bounding box.
        """
        if not (0 <= overlap < 1):
            raise ValueError("Overlap must be between 0 (no overlap) and 1 (complete overlap).")

        steps_x, steps_y = steps

        # Get the dimensions of the original image
        img_width, img_height = image.size

        # Calculate the window size based on the number of steps and overlap
        window_width = int(img_width / float(steps_x - steps_x*overlap + overlap))
        window_height = int(img_height / float(steps_y - steps_y*overlap + overlap))
        
        # Calculate the step sizes based on the window size and overlap
        step_size_x = int(window_width * (1 - overlap))
        step_size_y = int(window_height * (1 - overlap))
        
        # Create a 2D list to store the images with bounding boxes
        window_pieces = []

        # Iterate over the image using the sliding window
        for y in range(0, img_height - window_height + 1, step_size_y):
            row_pieces = []
            for x in range(0, img_width - window_width + 1, step_size_x):
                # Create a copy of the image to draw on
                annotated_image = image.copy()
                draw = ImageDraw.Draw(annotated_image)
                
                # Draw a red bounding box
                box = (x, y, x + window_width, y + window_height)
                draw.rectangle(box, outline='red', width=8)
                
                row_pieces.append(annotated_image)
            window_pieces.append(row_pieces)

        # Handle the case where the last windows may not align perfectly
        if (img_width - window_width) % step_size_x != 0:
            for row_idx, y in enumerate(range(0, img_height - window_height + 1, step_size_y)):
                # Create a copy of the image to draw on
                annotated_image = image.copy()
                draw = ImageDraw.Draw(annotated_image)
                
                box = (img_width - window_width, y, img_width, y + window_height)
                draw.rectangle(box, outline='red', width=8)
                
                window_pieces[row_idx].append(annotated_image)

        if (img_height - window_height) % step_size_y != 0:
            row_pieces = []
            for x in range(0, img_width - window_width + 1, step_size_x):
                # Create a copy of the image to draw on
                annotated_image = image.copy()
                draw = ImageDraw.Draw(annotated_image)
                
                box = (x, img_height - window_height, x + window_width, img_height)
                draw.rectangle(box, outline='red', width=8)
                
                row_pieces.append(annotated_image)
            window_pieces.append(row_pieces)

        if (img_width - window_width) % step_size_x != 0 and (img_height - window_height) % step_size_y != 0:
            # Create a copy of the image to draw on
            annotated_image = image.copy()
            draw = ImageDraw.Draw(annotated_image)
            
            box = (img_width - window_width, img_height - window_height, img_width, img_height)
            draw.rectangle(box, outline='red', width=8)
            
            window_pieces[-1].append(annotated_image)

        return window_pieces
    
    # TODO: add clustering like we had for OCR
    def get_text_elements(self) -> list[TextElement]:  
        if self.text_elements is not None:
            return self.text_elements
        
        def pdf_to_image_coords(bbox: list[float]) -> tuple[int, int, int, int]:
            x0, y0, x1, y1 = bbox
            page_image_info = self.get_page_image_info()
            img_height = page_image_info.height
            pdf_bytes = self._fetch_pdf_bytes(self.pdf_path)
            with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf_document:
                page = pdf_document[self.page_num]
                rotation = page.rotation
                
                if rotation == 0:
                    img_x0 = int(x0 * self.dpi_ratio)
                    img_y0 = int(img_height - y1 * self.dpi_ratio)
                    img_x1 = int(x1 * self.dpi_ratio)
                    img_y1 = int(img_height - y0 * self.dpi_ratio)
                elif rotation == 90:
                    img_x0 = int(img_height - y1 * self.dpi_ratio)
                    img_y0 = int(x0 * self.dpi_ratio)
                    img_x1 = int(img_height - y0 * self.dpi_ratio)
                    img_y1 = int(x1 * self.dpi_ratio)
                elif rotation == 180:
                    img_x0 = int(img_height - x1 * self.dpi_ratio)
                    img_y0 = int(img_height - y1 * self.dpi_ratio)
                    img_x1 = int(img_height - x0 * self.dpi_ratio)
                    img_y1 = int(img_height - y0 * self.dpi_ratio)
                elif rotation == 270:
                    img_x0 = int(y0 * self.dpi_ratio)
                    img_y0 = int(img_height - x1 * self.dpi_ratio)
                    img_x1 = int(y1 * self.dpi_ratio)
                    img_y1 = int(img_height - x0 * self.dpi_ratio)
            return img_x0, img_y0, img_x1, img_y1
        
        pdf_bytes = self._fetch_pdf_bytes(self.pdf_path)
        pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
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
        return self.text_elements
    
    
class PDFDocument:
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        pdf_bytes = self._fetch_pdf_bytes(pdf_path)
        with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf_document:
            self.num_pages = pdf_document.page_count
        
    def get_page(self, page_num: int, overlap: float = 0.5, dpi: int = DEFAULT_PNG_DPI, steps: tuple[int, int] = (4, 3)) -> PDFPage:
        return PDFPage(self.pdf_path, page_num, overlap, dpi, steps)

    def _fetch_pdf_bytes(self, pdf_path: str) -> bytes:
        if pdf_path.startswith("http://") or pdf_path.startswith("https://"):
            response = requests.get(pdf_path)
            response.raise_for_status()
            return response.content
        else:
            with open(pdf_path, "rb") as f:
                return f.read()