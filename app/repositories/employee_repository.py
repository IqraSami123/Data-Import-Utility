from collections.abc import Sequence
from sqlalchemy import func, insert, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.employee import Employee

class EmployeeRepository:
    def __init__(self, session: AsyncSession): self.session = session
    async def existing_emails(self, emails: set[str]) -> set[str]:
        if not emails: return set()
        normalized_email = func.lower(Employee.email)
        result = await self.session.scalars(select(normalized_email).where(normalized_email.in_(emails)))
        return set(result.all())
    async def bulk_create(self, records: Sequence[dict]) -> int:
        if not records: return 0
        try:
            await self.session.execute(insert(Employee), list(records))
            await self.session.commit()
        except SQLAlchemyError:
            await self.session.rollback()
            raise
        return len(records)
