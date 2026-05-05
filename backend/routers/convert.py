from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from backend.config import settings
from backend.database import get_conn, put_conn
from backend.security import validate_path
from backend.services.docx_to_pdf import convert as docx_to_pdf
from backend.services.file_service import get_file_path
from backend.services.pdf_to_docx import convert as pdf_to_docx

router = APIRouter(prefix="/convert", tags=["convert"])


class DocxToPdfRequest(BaseModel):
    file_id: str
    page_size: str = "A4"
    strip_metadata: bool = False
    custom_css: str = ""


class PdfToDocxRequest(BaseModel):
    file_id: str
    start_page: int | None = None
    end_page: int | None = None


def _insert_job(source_file_id: str, typ: str, status: str, output_path: Path | None, output_name: str, warnings: list, config: dict, error: str | None = None) -> dict:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO conversion_jobs
                (source_file_id, type, status, output_stored_name, output_display_name, output_size_bytes, warnings, error_msg, config)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id, source_file_id, type, status, output_stored_name, output_display_name, output_size_bytes, warnings, error_msg, created_at
                """,
                (
                    source_file_id,
                    typ,
                    status,
                    output_path.name if output_path else None,
                    output_name,
                    output_path.stat().st_size if output_path else None,
                    warnings,
                    error,
                    config,
                ),
            )
            row = cur.fetchone()
        conn.commit()
    finally:
        put_conn(conn)

    return {
        "id": str(row[0]),
        "source_file_id": str(row[1]),
        "type": row[2],
        "status": row[3],
        "output_name": row[5],
        "output_size_bytes": row[6],
        "warnings": row[7],
        "error_msg": row[8],
        "created_at": row[9].isoformat() if row[9] else None,
    }


@router.post("/docx-to-pdf")
async def convert_docx_to_pdf(body: DocxToPdfRequest):
    source_path = get_file_path(body.file_id)

    try:
        output_path, warnings = docx_to_pdf(
            source_path,
            page_size=body.page_size,
            strip_metadata=body.strip_metadata,
            custom_css=body.custom_css,
        )
        validate_path(output_path, settings.outputs_dir)
    except Exception as exc:
        _insert_job(
            body.file_id,
            "docx_to_pdf",
            "failed",
            None,
            "",
            [],
            {"page_size": body.page_size, "strip_metadata": body.strip_metadata},
            str(exc),
        )
        return JSONResponse(
            status_code=422,
            content={"detail": f"Conversion failed: {exc}", "code": "CONVERSION_FAILED"},
        )

    return _insert_job(
        body.file_id,
        "docx_to_pdf",
        "done",
        output_path,
        f"converted_{source_path.stem}.pdf",
        warnings,
        {"page_size": body.page_size, "strip_metadata": body.strip_metadata},
    )


@router.post("/pdf-to-docx")
async def convert_pdf_to_docx(body: PdfToDocxRequest):
    source_path = get_file_path(body.file_id)

    try:
        output_path = pdf_to_docx(
            source_path,
            start_page=body.start_page,
            end_page=body.end_page,
        )
        validate_path(output_path, settings.outputs_dir)
    except Exception as exc:
        _insert_job(
            body.file_id,
            "pdf_to_docx",
            "failed",
            None,
            "",
            [],
            {"start_page": body.start_page, "end_page": body.end_page},
            str(exc),
        )
        return JSONResponse(
            status_code=422,
            content={"detail": f"Conversion failed: {exc}", "code": "CONVERSION_FAILED"},
        )

    return _insert_job(
        body.file_id,
        "pdf_to_docx",
        "done",
        output_path,
        f"converted_{source_path.stem}.docx",
        [],
        {"start_page": body.start_page, "end_page": body.end_page},
    )
