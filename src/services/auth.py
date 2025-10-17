from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import get_password_hash
from models.user import User
from schemas.user import UserCreate

class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def register_user(self, user_data: UserCreate) -> User:
        """
        Register a new user with email and password
        
        Args:
            user_data: UserCreate schema with email, password, etc
            
        Returns:
            The created User object
            
        Raises:
            ValueError: If email is already registered
        """
        # Check if user already exists
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none() is not None:
            raise ValueError("Email already registered")
        
        # Create new user with hashed password
        hashed_password = get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user