from pathlib import Path
from uuid import uuid4

from pdf2docx import Converter

from backend.config import settings
from backend.security import check_pdf_encrypted, validate_path


def convert(source_path: Path, start_page: int | None, end_page: int | None) -> Path:
    check_pdf_encrypted(source_path)

    cv = Converter(str(source_path))
    out_name = f"{uuid4()}.docx"
    out_path = settings.outputs_dir / out_name
    validate_path(out_path, settings.outputs_dir)

    start = (start_page - 1) if start_page else 0
    end = end_page if end_page else None

    cv.convert(str(out_path), start=start, end=end)
    cv.close()

    return out_path
