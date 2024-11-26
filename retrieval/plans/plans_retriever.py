from retrieval.plans.models.gpt_page_model import GPTPageModel
from retrieval.plans.models.claude_pdf_model import ClaudePDFModel
from project import Project
import pymupdf
import base64
from io import BytesIO

class PlansRetriever:
    def __init__(self, plans_file: str):
        self.gpt_model = GPTPageModel()
        self.claude_model = ClaudePDFModel()
        # NOTE: only need one of these once we choose a model
        self.pdf_base64 = self._pdf_to_base64(plans_file)
        self.plans_pages = self._pdf_to_png_base64(plans_file)
        
    def _pdf_to_base64(self, pdf_path: str) -> str:
        with open(pdf_path, "rb") as file:
            return base64.b64encode(file.read()).decode("utf-8")

    def _pdf_to_png_base64(self, pdf_path: str) -> list[str]:
        # TODO: handle pdf from remote url
        with pymupdf.open(pdf_path) as pdf_file:
            pages = []
            for i in range(len(pdf_file)):
                page = pdf_file[i]
                pix = page.get_pixmap()
                buffer = BytesIO()
                pix.pil_save(buffer, format='PNG')

                buffer.seek(0)
                image_data = buffer.read()
                pages.append(base64.b64encode(image_data).decode('utf-8'))

        return pages
    
    def retrieve_info_from_pdf(self, project: Project, num_iterations: int = 3) -> Project:
        for _ in range(num_iterations):
            remaining_fields = project.get_json_remaining_fields()
            if len(remaining_fields) == 0:
                break
            response = self.claude_model.get_response(str(remaining_fields), self.pdf_base64)
            print(response)
            project = project.model_copy(update=response)
        return project
        
    def retrieve_info_from_pages(self, project: Project) -> Project:
        for page in self.plans_pages:
            # all fields we haven't yet retrieved
            remaining_fields = project.get_json_remaining_fields()
            if len(remaining_fields) == 0:
                break
            response = self.gpt_model.get_response(str(remaining_fields), f"data:image/png;base64,{page}")
            print(response)
            project = project.model_copy(update=response)

        return project
