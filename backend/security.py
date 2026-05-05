import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from pypdf import PdfReader, PdfWriter

from backend.config import settings


class SecurityError(HTTPException):
    def __init__(self, detail: str, code: str):
        self.code = code
        super().__init__(status_code=422, detail=detail)


def validate_magic_bytes(path: Path, expected: bytes) -> None:
    with open(path, "rb") as f:
        header = f.read(len(expected))
    if header != expected:
        raise SecurityError(
            detail=f"Magic bytes mismatch for {path.name}",
            code="INVALID_FILE",
        )


def validate_docx_magic(path: Path) -> None:
    validate_magic_bytes(path, b"PK")


def validate_pdf_magic(path: Path) -> None:
    validate_magic_bytes(path, b"%PDF-")


def validate_mime_type(mime_type: str) -> None:
    if mime_type not in settings.allowed_mime_types:
        raise SecurityError(
            detail=f"MIME type {mime_type} not allowed",
            code="UNSUPPORTED_FORMAT",
        )


def validate_file_size(size: int) -> None:
    if size > settings.max_file_size:
        raise SecurityError(
            detail="File exceeds 50 MB limit",
            code="SIZE_EXCEEDED",
        )


def sanitise_filename(original_name: str) -> str:
    suffix = Path(original_name).suffix.lower()
    if suffix not in settings.allowed_extensions:
        raise SecurityError(
            detail=f"Extension {suffix} not allowed",
            code="UNSUPPORTED_FORMAT",
        )
    return f"{uuid4()}{suffix}"


def validate_path(path: Path, base_dir: Path) -> None:
    resolved = path.resolve()
    base = base_dir.resolve()
    if not str(resolved).startswith(str(base)):
        raise SecurityError(
            detail="Path traversal attempt detected",
            code="INVALID_FILE",
        )


def sha256_checksum(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pdf_encrypted(path: Path) -> None:
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        raise SecurityError(
            detail=f"Cannot read PDF: {exc}",
            code="INVALID_FILE",
        ) from exc
    if reader.is_encrypted:
        raise SecurityError(
            detail="Encrypted PDFs are not supported",
            code="ENCRYPTED_PDF",
        )


def strip_pdf_js(path: Path) -> None:
    reader = PdfReader(str(path))
    writer = PdfWriter()
    for page in reader.pages:
        if "/AA" in page:
            del page["/AA"]
        if "/JS" in page:
            del page["/JS"]
        if "/JavaScript" in page:
            del page["/JavaScript"]
        writer.add_page(page)
    with open(path, "wb") as f:
        writer.write(f)
