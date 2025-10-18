from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime, Enum as PgEnum, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import relationship

from .database import Base

class TaskStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    CODING = "coding"
    COMPLETED = "completed"
    FAILED = "failed"

class Task(Base):
    __tablename__ = "tasks"

    id = Column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PgUUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    priority = Column(Text, nullable=True)
    status = Column(PgEnum(TaskStatus), default=TaskStatus.PENDING)
    metadata_ = Column(Text, name="metadata", nullable=True)
    context = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error = Column(Text, nullable=True)
    
    user = relationship("User", back_populates="tasks")

    __table_args__ = (
        Index("idx_task_status", "status"),
        Index("idx_task_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<Task(id={self.id}, name={self.name}, status={self.status})>"