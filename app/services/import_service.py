import asyncio
import io
import logging
from pathlib import Path
from typing import Any
import pandas as pd
from pandas.errors import EmptyDataError
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.exceptions import (
    CorruptedFileError,
    DatabaseOperationError,
    EmptyFileError,
    FileTooLargeError,
    MissingColumnsError,
    UnsupportedFileError,
)
from app.repositories.employee_repository import EmployeeRepository
from app.schemas.imports import ImportResponse
from app.validators.employee_validator import REQUIRED_COLUMNS, validate_rows

logger = logging.getLogger(__name__)
class ImportService:
    def __init__(self, repository: EmployeeRepository): self.repository = repository
    async def import_file(self, filename: str | None, content: bytes) -> ImportResponse:
        suffix = Path(filename or "").suffix.lower()
        if suffix not in {".csv", ".xlsx", ".xls"}:
            raise UnsupportedFileError("Only CSV, XLS and XLSX files are allowed.")
        if not content:
            raise EmptyFileError("This file is empty.")
        if len(content) > settings.max_upload_bytes:
            raise FileTooLargeError(
                f"The uploaded file exceeds the maximum allowed size of {settings.max_upload_size_mb} MB."
            )
        logger.info("Processing started: %s", filename)
        rows = await asyncio.to_thread(self._read_rows, content, suffix)
        if not rows:
            message = "This file is empty." if suffix == ".csv" else "This Excel file contains no records."
            raise EmptyFileError(message)
        columns = {str(key).strip().lower() for key in rows[0].keys()}
        missing = set(REQUIRED_COLUMNS) - columns
        if missing:
            raise MissingColumnsError("Missing required columns:\n" + ", ".join(sorted(missing)))
        normalized_rows = [{str(k).strip().lower(): v for k, v in row.items()} for row in rows]
        emails = {str(row.get("email", "")).strip().lower() for row in normalized_rows if row.get("email")}
        try:
            existing = await self.repository.existing_emails(emails)
        except SQLAlchemyError as exc:
            logger.exception("Database failure while checking duplicate emails")
            raise DatabaseOperationError("Could not validate existing employee records.") from exc
        valid, invalid = validate_rows(normalized_rows, existing)
        try: inserted = await self.repository.bulk_create(valid)
        except SQLAlchemyError as exc:
            logger.exception("Database failure during import")
            raise DatabaseOperationError("Could not save valid records. No records were imported.") from exc
        logger.info("Processing completed: filename=%s inserted=%d invalid=%d", filename, inserted, len(invalid))
        return ImportResponse(total_records=len(rows), valid_records=len(valid), invalid_records=len(invalid), inserted_records=inserted, valid_data=[self._jsonable(item) for item in valid], invalid_data=invalid)
    @staticmethod
    def _read_rows(content: bytes, suffix: str) -> list[dict[str, Any]]:
        try:
            reader = pd.read_csv if suffix == ".csv" else pd.read_excel
            frame = reader(io.BytesIO(content))
            return frame.to_dict(orient="records")
        except EmptyDataError as exc:
            if suffix == ".csv":
                raise EmptyFileError("This file is empty.") from exc
            raise EmptyFileError("This Excel file contains no records.") from exc
        except Exception as exc:
            if suffix in {".xlsx", ".xls"}:
                raise CorruptedFileError("The uploaded Excel file is corrupted.") from exc
            raise CorruptedFileError("The uploaded CSV file could not be read.") from exc
    @staticmethod
    def _jsonable(record: dict[str, Any]) -> dict[str, Any]:
        return {key: str(value) if key == "salary" else value for key, value in record.items()}
