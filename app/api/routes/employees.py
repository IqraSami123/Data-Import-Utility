import logging
from fastapi import APIRouter, Depends, File, UploadFile
from app.api.deps import get_import_service
from app.schemas.imports import ImportResponse
from app.services.import_service import ImportService
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/employees", tags=["employees"])
@router.post("/import", response_model=ImportResponse)
async def import_file(file: UploadFile = File(...), service: ImportService = Depends(get_import_service)) -> ImportResponse:
    logger.info("Upload started: filename=%s", file.filename)
    content = await file.read()
    return await service.import_file(file.filename, content)
