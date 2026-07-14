from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_session
from app.repositories.employee_repository import EmployeeRepository
from app.services.import_service import ImportService
def get_import_service(session: AsyncSession = Depends(get_session)) -> ImportService:
    return ImportService(EmployeeRepository(session))
