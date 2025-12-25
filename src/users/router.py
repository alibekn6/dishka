"""
User Router - HTTP endpoints.

This is where Dishka really shines compared to FastAPI's built-in DI.
"""

from fastapi import APIRouter, status
from dishka.integrations.fastapi import FromDishka, DishkaRoute

from src.users.service import UserService
from src.users.schema import UserCreate, UserUpdate, UserResponse


# Option 1: Use DishkaRoute for automatic injection (recommended)
# No need for @inject decorator when using DishkaRoute
router = APIRouter(
    prefix="/users",
    tags=["users"],
    route_class=DishkaRoute  # This enables automatic Dishka injection
)


@router.get("/", response_model=list[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    service: FromDishka[UserService] = None,  # Dishka injects this!
) -> list[UserResponse]:
    """
    Get all users with pagination.
    
    Key differences from FastAPI's Depends:
    
    FastAPI way:
    ```python
    @router.get("/")
    async def get_users(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db),
        service: UserService = Depends(UserService)
    ):
        # service needs db, you manage the dependency chain
        return await service.get_users(skip, limit)
    ```
    
    Dishka way:
    - Just type hint with FromDishka[Service]
    - Dishka resolves entire dependency tree automatically
    - Service gets Repository, Repository gets AsyncSession
    - Cleaner, less boilerplate, type-safe
    """
    return await service.get_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """
    Get a specific user by ID.
    
    Notice how clean this is - just declare what you need!
    No manual dependency wiring, no Depends() everywhere.
    """
    return await service.get_user(user_id)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """
    Create a new user.
    
    The service is automatically created with all its dependencies:
    UserService -> UserRepository -> AsyncSession
    
    When the request completes, AsyncSession is automatically
    committed and closed (defined in our Provider).
    """
    return await service.create_user(user_data)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """Update an existing user."""
    return await service.update_user(user_id, user_data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    service: FromDishka[UserService] = None,
) -> None:
    """Delete a user."""
    await service.delete_user(user_id)


# Option 2: Without DishkaRoute, use @inject decorator
# This is useful for routers where you don't want to change route_class
"""
from dishka.integrations.fastapi import inject

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
@inject  # Add this decorator when not using DishkaRoute
async def get_users(
    skip: int = 0,
    limit: int = 100,
    service: FromDishka[UserService] = None,
):
    return await service.get_users(skip=skip, limit=limit)
"""
