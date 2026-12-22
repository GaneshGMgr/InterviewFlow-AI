# app/api/ingestion.py

import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT
from app.database.connection import get_db
from app.schemas.ingestion import ChunkingStrategy, IngestionResponse
from app.services.ingestion_service import IngestionService


router = APIRouter(
    prefix="/api/v1/ingestion",
    tags=["Document Ingestion"],
)

UPLOAD_DIRECTORY = PROJECT_ROOT / "data" / "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@router.post(
    "/upload",
    response_model=IngestionResponse,
    status_code=201,
)
def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: ChunkingStrategy = Form("recursive"),
    chunk_size: int = Form(500),
    chunk_overlap: int = Form(50),
    db: Session = Depends(get_db),
) -> IngestionResponse:
    """Upload, process, embed, and store a document."""

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    if chunk_size <= 0 or chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise HTTPException(
            status_code=400,
            detail="Invalid chunk size or overlap.",
        )

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)

    # Give every uploaded file a unique stored filename.
    original_filename = Path(file.filename or "upload").name
    upload_directory = UPLOAD_DIRECTORY / str(uuid4())
    upload_directory.mkdir(parents=True, exist_ok=True)

    file_path = upload_directory / original_filename

    try:
        with file_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        service = IngestionService(db)

        try:
            document = service.ingest_file(
                file_path=file_path,
                chunking_strategy=chunking_strategy,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )
            return IngestionResponse.model_validate(document)
        finally:
            service.close()

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        ) from error

    finally:
        file.file.close()
