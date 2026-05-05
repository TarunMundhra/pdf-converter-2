import os
from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    db_url: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/pdfconverter")
    uploads_dir: Path = BASE_DIR.parent / "uploads"
    outputs_dir: Path = BASE_DIR.parent / "outputs"
    max_file_size: int = 50 * 1024 * 1024  # 50 MB
    allowed_mime_types: tuple[str, ...] = (
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    allowed_extensions: tuple[str, ...] = (".pdf", ".docx")


settings = Settings()

settings.uploads_dir.mkdir(parents=True, exist_ok=True)
settings.outputs_dir.mkdir(parents=True, exist_ok=True)
