from fastapi import APIRouter, File, UploadFile

from backend.services.file_service import delete_upload, list_uploads, save_upload

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    return save_upload(file)


@router.get("")
async def list_files():
    return list_uploads()


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    return delete_upload(file_id)
