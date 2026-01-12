from fastapi import UploadFile
from PyPDF2 import PdfReader

def extract_text_from_file(file: UploadFile) -> str:
    if file.content_type == "application/pdf":
        # read bytes
        data = file.file.read()
        try:
            reader = PdfReader(data)
        except Exception:
            # try saving to disk fallback
            data = data
        text_parts = []
        try:
            for page in reader.pages:
                text_parts.append(page.extract_text() or "")
        except Exception:
            pass
        return "\n".join(text_parts)
    elif file.content_type == "text/plain":
        data = file.file.read()
        try:
            return data.decode('utf-8')
        except Exception:
            return data.decode('latin-1', errors='ignore')
    return ""
