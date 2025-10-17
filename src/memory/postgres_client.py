from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.task import Task, TaskStatus

class PostgresClient:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_task(self, user_id: UUID, context: Optional[str] = None) -> Task:
        task = Task(user_id=user_id, context=context)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task
    
    async def get_task(self, task_id: UUID) -> Optional[Task]:
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()
    
    async def update_task_status(self, task_id: UUID, status: TaskStatus) -> Optional[Task]:
        await self.session.execute(
            update(Task).where(Task.id == task_id).values(status=status)
        )
        await self.session.commit()
        return await self.get_task(task_id)
    
    async def get_tasks_by_user(self, user_id: UUID, limit: int = 100) -> List[Task]:
        result = await self.session.execute(
            select(Task).where(Task.user_id == user_id).limit(limit)
        )
        return list(result.scalars().all())
    
    async def delete_task(self, task_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Task).where(Task.id == task_id)
        )
        await self.session.commit()
        return result.rowcount > 0