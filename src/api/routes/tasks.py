from fastapi import APIRouter, Depends, WebSocket, Request, status, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime
import uuid
from sqlalchemy import insert, select

from src.api.middleware.auth import get_api_key
from src.api.middleware.rate_limit import limiter
from src.models.database import AsyncSession, get_db
from src.models.task import Task
from src.api.schemas.task_request import TaskCreateRequest
from src.api.schemas.task_response import TaskResponse, TaskStatus

router = APIRouter(
    dependencies=[Depends(get_api_key)],
    tags=["tasks"],
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Invalid API Key"},
        status.HTTP_429_TOO_MANY_REQUESTS: {"description": "Rate limit exceeded"}
    }
)

@router.post(
    "/task/create",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Validation Error"}
    }
)
@limiter.limit("10/minute")
async def create_task(
    request: Request,
    task_data: TaskCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new task with:
    - name: Required task name (1-100 chars)
    - description: Optional description (max 500 chars)
    - priority: Priority level (1-5)
    - metadata: Optional additional data
    """
    try:
        # Generate task ID and creation timestamp
        task_id = str(uuid.uuid4())
        created_at = datetime.utcnow()
        
        # Create database record
        task = Task(
            id=task_id,
            name=task_data.name,
            description=task_data.description,
            priority=task_data.priority,
            status=TaskStatus.PENDING.value,
            metadata=task_data.metadata,
            created_at=created_at
        )
        
        db.add(task)
        await db.commit()
        await db.refresh(task)
        
        # Create response
        return TaskResponse(
            task_id=task_id,
            status=TaskStatus.PENDING,
            created_at=created_at,
            metadata=task_data.metadata
        )
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create task: {str(e)}"
        )

@router.get(
    "/task/status/{task_id}",
    response_model=TaskResponse,
    responses={
        status.HTTP_404_NOT_FOUND: {"description": "Task not found"}
    }
)
@limiter.limit("60/minute")
async def get_task_status(
    task_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Check status of an existing task"""
    try:
        # Query database for task
        result = await db.execute(
            select(Task).where(Task.id == task_id)
        )
        task = result.scalar_one_or_none()
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
            
        return TaskResponse(
            task_id=task.id,
            status=TaskStatus(task.status),
            created_at=task.created_at,
            completed_at=task.completed_at,
            error=task.error,
            metadata=task.metadata
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch task status: {str(e)}"
        )

# TODO: Implement WebSocket endpoint when real-time updates are needed
# @router.websocket("/ws/task/{task_id}")
# async def websocket_task_updates(websocket: WebSocket, task_id: str):
#     """WebSocket for real-time task updates"""
#     await websocket.accept()
#     while True:
#         await websocket.send_json({"status": "pending", "task_id": task_id})
#         await asyncio.sleep(5)