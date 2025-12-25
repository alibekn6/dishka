"""
User Repository - Data access layer.

In clean architecture:
Repository -> handles DB operations
Service -> handles business logic
Router -> handles HTTP requests

With Dishka, each layer gets dependencies injected automatically.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.users.model import User
from src.users.schema import UserCreate, UserUpdate


class UserRepository:
    """
    Repository pattern for User data access.
    
    FastAPI way (manual Depends):
    ```python
    class UserRepository:
        def __init__(self, db: AsyncSession = Depends(get_db)):
            self.db = db
    ```
    
    Dishka way (automatic injection):
    Just declare the dependency in __init__, Dishka resolves it.
    """
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Dishka automatically provides AsyncSession based on type hint.
        No Depends() needed!
        """
        self.db = db
    
    async def get_by_id(self, user_id: int) -> User | None:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        """Get all users with pagination."""
        result = await self.db.execute(
            select(User).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def create(self, user_data: UserCreate) -> User:
        """Create a new user."""
        user = User(**user_data.model_dump())
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def update(self, user: User, user_data: UserUpdate) -> User:
        """Update existing user."""
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def delete(self, user: User) -> None:
        """Delete a user."""
        await self.db.delete(user)
        await self.db.flush()
