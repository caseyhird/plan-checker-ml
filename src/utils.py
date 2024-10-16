import base64
from fastapi import UploadFile


async def file_to_base64(file: UploadFile) -> str:
    image_bytes = await file.read()
    mime_type = file.content_type
    base64_string = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{base64_string}"
