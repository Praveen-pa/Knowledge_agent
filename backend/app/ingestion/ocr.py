from PIL import Image
import pytesseract
from app.utils.logger import log_info, log_error
import os

def run_ocr(filepath: str) -> str:
    """
    Accepts image file or PDF path (single-page). For PDFs, we assume user
    will convert pages to images externally for now (or extend later).
    """
    try:
        if not os.path.exists(filepath):
            raise FileNotFoundError(filepath)
        # PIL can open many image formats. For PDFs, pillow may need pdfium or convert externally.
        img = Image.open(filepath)
        text = pytesseract.image_to_string(img)
        return text
    except Exception as e:
        log_error(f"OCR failed for {filepath}: {e}")
        return ""
