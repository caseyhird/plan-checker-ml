import pymupdf
import base64
from io import BytesIO
from pydantic import BaseModel

DEFAULT_PDF_DPI = 72
DEFAULT_PNG_DPI = 300

class ImageInfo(BaseModel):
    base64: str
    width: int
    height: int
    dpi_ratio: float
    
    def get_summary(self) -> str:
        return f"Width: {self.width}, Height: {self.height}"

class PDFPNGConverter:
    
    def convert(self, pdf_path: str, page_num: int, dpi: int = DEFAULT_PNG_DPI) -> ImageInfo:
        """
        Returns a url (base64 encoded) to the page of the plans that is needed for the question
        """

        try:
            dpi_ratio = dpi / DEFAULT_PDF_DPI
            with pymupdf.open(pdf_path) as pdf_file:
                page = pdf_file[page_num]
                pix = page.get_pixmap(matrix=pymupdf.Matrix(dpi_ratio, dpi_ratio))
                buffer = BytesIO()
                pix.pil_save(buffer, format='PNG')

                buffer.seek(0)
                image_data = buffer.read()

            return ImageInfo(
                base64=base64.standard_b64encode(image_data).decode("utf-8"),
                width=pix.width,
                height=pix.height,
                dpi_ratio=dpi_ratio
            )

        except Exception as e:
            raise RuntimeError(f"Error retrieving plans: {e}")

