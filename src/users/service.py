"""
User Service - Business logic layer.

Service layer handles:
- Business rules and validations
- Orchestrating multiple repository calls
- Error handling and domain logic
"""

from fastapi import HTTPException, status

from src.users.repository import UserRepository
from src.users.schema import UserCreate, UserUpdate, UserResponse


class UserService:
    """
    Service layer for user business logic.
    
    Comparison with FastAPI's built-in DI:
    
    FastAPI way:
    ```python
    class UserService:
        def __init__(self, repo: UserRepository = Depends()):
            self.repo = repo
    
    @app.get("/users/{id}")
    def get_user(
        user_id: int,
        service: UserService = Depends(UserService)  # manual dependency
    ):
        return service.get(user_id)
    ```
    
    Dishka way:
    - Cleaner: no Depends() boilerplate
    - Type-safe: IDE knows all types
    - Testable: easy to mock dependencies
    - Scoped: automatic lifecycle management
    """
    
    def __init__(self, repository: UserRepository) -> None:
        """
        Dishka injects UserRepository automatically.
        UserRepository itself gets AsyncSession injected.
        Dishka resolves the entire dependency tree!
        """
        self.repository = repository
    
    async def get_user(self, user_id: int) -> UserResponse:
        """Get user by ID or raise 404."""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        return UserResponse.model_validate(user)
    
    async def get_users(self, skip: int = 0, limit: int = 100) -> list[UserResponse]:
        """Get all users with pagination."""
        users = await self.repository.get_all(skip=skip, limit=limit)
        return [UserResponse.model_validate(user) for user in users]
    
    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """
        Create a new user.
        Business rule: email must be unique.
        """
        # Check if email already exists
        existing_user = await self.repository.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        user = await self.repository.create(user_data)
        return UserResponse.model_validate(user)
    
    async def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        """Update existing user."""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        # If updating email, check for uniqueness
        if user_data.email and user_data.email != user.email:
            existing = await self.repository.get_by_email(user_data.email)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
        
        updated_user = await self.repository.update(user, user_data)
        return UserResponse.model_validate(updated_user)
    
    async def delete_user(self, user_id: int) -> None:
        """Delete a user."""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id {user_id} not found"
            )
        
        await self.repository.delete(user)
