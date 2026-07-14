from decimal import Decimal
from typing import Any
from pydantic import BaseModel, EmailStr, Field

class EmployeeImport(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    department: str = Field(min_length=1, max_length=255)
    salary: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

class InvalidRecord(BaseModel):
    row_number: int
    reason: str
    data: dict[str, Any]

class ImportResponse(BaseModel):
    total_records: int
    valid_records: int
    invalid_records: int
    inserted_records: int
    valid_data: list[dict[str, Any]]
    invalid_data: list[InvalidRecord]

class ErrorResponse(BaseModel):
    detail: str
