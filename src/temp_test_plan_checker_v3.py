from plan_checker_v3 import check_plan
from io import BytesIO
from dataclasses import dataclass
from datetime import datetime
@dataclass
class MockUploadFile:
    filename: str
    file: BytesIO
    content_type: str

def _create_mock_upload_file(plans_pdf_name: str):
    with open(f"test/test_data/{plans_pdf_name}", "rb") as f:
        file_content = f.read()
        return MockUploadFile(
            filename=plans_pdf_name,
            file=BytesIO(file_content),
            content_type="application/pdf",
        )

def _parse_codes_html():
    with open("test/test_data/codes/sample.html", "r") as f:
        return f.read()
    
def _read_codes_txt():
    with open("test/test_data/codes/san_francisco-ca-electrical.txt", "r") as f:
        return f.read()

def _save_analysis_results(result: str, plans_pdf_name: str):
    # print(f" Found {len(result)} results")
    # for i, r in enumerate(result[:2]):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    with open(f"analysis_{timestamp}_{plans_pdf_name}.txt", "w") as f:
        f.write(result)

def test_check_plan():
    from time import time
    start_time = time()
    plans_pdf_name = "plans_REV2_60_Carmelita.pdf"
    file = _create_mock_upload_file(plans_pdf_name)
    codes_text = _read_codes_txt()
    analysis = check_plan(file, codes_text, plans_pdf_name)
    _save_analysis_results(analysis, plans_pdf_name)
    end_time = time()
    print(f"Time taken: {(end_time - start_time):.3f} seconds")


if __name__ == "__main__":
    test_check_plan()
