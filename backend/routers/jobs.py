from fastapi import APIRouter
from fastapi.responses import FileResponse, JSONResponse

from backend.config import settings
from backend.database import get_conn, put_conn
from backend.security import validate_path

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _row_to_dict(row) -> dict:
    return {
        "id": str(row[0]),
        "source_file_id": str(row[1]) if row[1] else None,
        "type": row[2],
        "status": row[3],
        "output_stored_name": row[4],
        "output_display_name": row[5],
        "output_size_bytes": row[6],
        "warnings": row[7],
        "error_msg": row[8],
        "config": row[9],
        "created_at": row[10].isoformat() if row[10] else None,
    }


@router.get("")
async def list_jobs(page: int = 1, limit: int = 20):
    offset = (page - 1) * limit
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, source_file_id, type, status, output_stored_name,
                       output_display_name, output_size_bytes, warnings, error_msg, config, created_at
                FROM conversion_jobs
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
            rows = cur.fetchall()
    finally:
        put_conn(conn)

    return {"items": [_row_to_dict(r) for r in rows]}


@router.get("/{job_id}")
async def get_job(job_id: str):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, source_file_id, type, status, output_stored_name,
                       output_display_name, output_size_bytes, warnings, error_msg, config, created_at
                FROM conversion_jobs WHERE id = %s
                """,
                (job_id,),
            )
            row = cur.fetchone()
    finally:
        put_conn(conn)

    if not row:
        return JSONResponse(status_code=404, content={"detail": "Job not found", "code": "NOT_FOUND"})
    return _row_to_dict(row)


@router.get("/{job_id}/download")
async def download_job(job_id: str):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT output_stored_name, output_display_name, type FROM conversion_jobs WHERE id = %s",
                (job_id,),
            )
            row = cur.fetchone()
    finally:
        put_conn(conn)

    if not row or not row[0]:
        return JSONResponse(status_code=404, content={"detail": "Output not found", "code": "NOT_FOUND"})

    stored_name, display_name, typ = row
    path = settings.outputs_dir / stored_name
    validate_path(path, settings.outputs_dir)

    if not path.exists():
        return JSONResponse(status_code=404, content={"detail": "File missing on disk", "code": "NOT_FOUND"})

    mime = "application/pdf" if typ == "docx_to_pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    return FileResponse(
        path,
        media_type=mime,
        filename=display_name or stored_name,
        headers={"Content-Disposition": f'attachment; filename="{display_name or stored_name}"'},
    )
