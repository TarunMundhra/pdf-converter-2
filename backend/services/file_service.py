from pathlib import Path
from uuid import UUID

from fastapi import UploadFile
from pypdf import PdfReader

from backend.config import settings
from backend.database import get_conn, put_conn
from backend.security import (
    check_pdf_encrypted,
    sanitise_filename,
    sha256_checksum,
    strip_pdf_js,
    validate_docx_magic,
    validate_file_size,
    validate_mime_type,
    validate_path,
    validate_pdf_magic,
    SecurityError,
)


def save_upload(file: UploadFile) -> dict:
    if not file.filename:
        raise ValueError("Missing filename")

    data = file.file.read()
    size = len(data)
    validate_file_size(size)
    validate_mime_type(file.content_type or "")

    stored_name = sanitise_filename(file.filename)
    dest = settings.uploads_dir / stored_name
    validate_path(dest, settings.uploads_dir)

    with open(dest, "wb") as f:
        f.write(data)

    if stored_name.endswith(".docx"):
        validate_docx_magic(dest)
    elif stored_name.endswith(".pdf"):
        validate_pdf_magic(dest)
        check_pdf_encrypted(dest)
        strip_pdf_js(dest)

    checksum = sha256_checksum(dest)

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO uploaded_files (stored_name, original_name, mime_type, size_bytes, checksum)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, stored_name, original_name, mime_type, size_bytes, checksum, created_at
                """,
                (stored_name, file.filename, file.content_type, size, checksum),
            )
            row = cur.fetchone()
        conn.commit()
    finally:
        put_conn(conn)

    return {
        "id": str(row[0]),
        "stored_name": row[1],
        "original_name": row[2],
        "mime_type": row[3],
        "size_bytes": row[4],
        "checksum": row[5],
        "created_at": row[6].isoformat() if row[6] else None,
    }


def list_uploads() -> list[dict]:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, stored_name, original_name, mime_type, size_bytes, checksum, created_at
                FROM uploaded_files
                ORDER BY created_at DESC
                """
            )
            rows = cur.fetchall()
    finally:
        put_conn(conn)

    return [
        {
            "id": str(r[0]),
            "stored_name": r[1],
            "original_name": r[2],
            "mime_type": r[3],
            "size_bytes": r[4],
            "checksum": r[5],
            "created_at": r[6].isoformat() if r[6] else None,
        }
        for r in rows
    ]


def delete_upload(file_id: str) -> dict:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT stored_name FROM uploaded_files WHERE id = %s",
                (file_id,),
            )
            row = cur.fetchone()
            if not row:
                raise SecurityError("File not found", "NOT_FOUND")
            stored_name = row[0]

            cur.execute("DELETE FROM uploaded_files WHERE id = %s", (file_id,))
        conn.commit()
    finally:
        put_conn(conn)

    path = settings.uploads_dir / stored_name
    validate_path(path, settings.uploads_dir)
    if path.exists():
        path.unlink()

    return {"deleted": True}


def get_file_path(file_id: str) -> Path:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT stored_name FROM uploaded_files WHERE id = %s",
                (file_id,),
            )
            row = cur.fetchone()
            if not row:
                raise SecurityError("File not found", "NOT_FOUND")
    finally:
        put_conn(conn)

    path = settings.uploads_dir / row[0]
    validate_path(path, settings.uploads_dir)
    return path


def get_pdf_page_count(path: Path) -> int:
    try:
        reader = PdfReader(str(path))
        return len(reader.pages)
    except Exception:
        return 0
