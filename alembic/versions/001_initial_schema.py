"""initial_schema

Revision ID: 001
Revises: 
Create Date: 2025-10-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    
    # Create tasks table
    op.create_table(
        'tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id')),
        sa.Column('status', sa.Enum('pending', 'planning', 'coding', 'completed', 'failed', name='taskstatus'), nullable=False),
        sa.Column('context', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    
    # Create indexes
    op.create_index('idx_task_status', 'tasks', ['status'])
    op.create_index('idx_task_created_at', 'tasks', ['created_at'])


def downgrade():
    op.drop_index('idx_task_created_at', 'tasks')
    op.drop_index('idx_task_status', 'tasks')
    op.drop_table('tasks')
    op.drop_table('users')