import pymupdf
import base64
from io import BytesIO
from pydantic import BaseModel
from PIL import Image, ImageDraw

DEFAULT_PDF_DPI = 72
DEFAULT_PNG_DPI = 300

class ImageInfo(BaseModel):
    base64: str
    width: int
    height: int
    
    def get_summary(self) -> str:
        return f"Width: {self.width}, Height: {self.height}"


class PageInfo(BaseModel):
    page_num: int
    dpi_ratio: float
    base_image_info: ImageInfo
    split_image_info: list[list[ImageInfo]]
    
class PDFPNGConverter:
    
    def convert(self, pdf_path: str, page_num: int, steps: tuple[int, int], overlap: float = 0.5, dpi: int = DEFAULT_PNG_DPI) -> PageInfo:
        """
        Returns a url (base64 encoded) to the page of the plans that is needed for the question
        """

        try:
            dpi_ratio = dpi / DEFAULT_PDF_DPI
            pil_image = self._to_png_pil_image(pdf_path, page_num, dpi_ratio)
            window_pieces = self._sliding_window_with_steps(pil_image, steps, overlap)
            
            image_info_list = []
            for row in window_pieces:
                row_image_info_list = []
                for piece in row:
                    row_image_info_list.append(self._to_image_info(piece))
                image_info_list.append(row_image_info_list)
            
            return PageInfo(
                page_num=page_num,
                dpi_ratio=dpi_ratio,
                base_image_info=self._to_image_info(pil_image),
                split_image_info=image_info_list
            )

        except Exception as e:
            raise RuntimeError(f"Error retrieving plans: {e}")
        
    def _to_image_info(self, image: Image.Image) -> ImageInfo:
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        base64_string = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return ImageInfo(base64=base64_string, width=image.width, height=image.height)

        
    def _to_png_pil_image(self, pdf_path: str, page_num: int, dpi_ratio: float) -> Image.Image:
        with pymupdf.open(pdf_path) as pdf_file:
            page = pdf_file[page_num]
            pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi_ratio, dpi_ratio))
            buffer = BytesIO()
            pix.pil_save(buffer, format='PNG')
            
            buffer.seek(0)
            return Image.open(buffer)

    def _sliding_window_with_steps(
        self,
        image: Image.Image, 
        steps: tuple[int, int], 
        overlap: float
    ) -> list[list[Image.Image]]:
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
                window_piece = image.crop(box)
                row_pieces.append(window_piece)
            window_pieces.append(row_pieces)

        # Handle the case where the last windows may not align perfectly
        if (img_width - window_width) % step_size_x != 0:
            for row_idx, y in enumerate(range(0, img_height - window_height + 1, step_size_y)):
                box = (img_width - window_width, y, img_width, y + window_height)
                window_pieces[row_idx].append(image.crop(box))
        if (img_height - window_height) % step_size_y != 0:
            row_pieces = []
            for x in range(0, img_width - window_width + 1, step_size_x):
                box = (x, img_height - window_height, x + window_width, img_height)
                row_pieces.append(image.crop(box))
            window_pieces.append(row_pieces)
        if (img_width - window_width) % step_size_x != 0 and (img_height - window_height) % step_size_y != 0:
            box = (img_width - window_width, img_height - window_height, img_width, img_height)
            window_pieces[-1].append(image.crop(box))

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