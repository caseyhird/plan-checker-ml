import pymupdf
import base64
from io import BytesIO

class PlansRetriever:
    def __init__(self, plans_file_path: str):
        self.plans_file_path = plans_file_path
    
    # TODO: Implement something to actually search for the piece(s) of the plans needed for a question
    
    def mock_retrieve_plans(self, page_num: int) -> str:
        """
        Returns a url (base64 encoded) to the page of the plans that is needed for the question
        """

        try:
            with pymupdf.open(self.plans_file_path) as pdf_file:
                page = pdf_file[page_num]
                pix = page.get_pixmap()
                buffer = BytesIO()
                pix.pil_save(buffer, format='PNG')

                buffer.seek(0)
                image_data = buffer.read()

            # return f"data:image/png;base64,{base64.b64encode(image_data).decode('utf-8')}"
            return base64.standard_b64encode(image_data).decode("utf-8")

        except Exception as e:
            raise RuntimeError(f"Error retrieving plans: {e}")

