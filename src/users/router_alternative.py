"""
Alternative router pattern using @inject decorator.

This shows another way to use Dishka without DishkaRoute.
Use this when you want more control over route_class or
when working with WebSockets.
"""

from fastapi import APIRouter, status, WebSocket
from dishka.integrations.fastapi import FromDishka, inject
from dishka import AsyncContainer

from src.users.service import UserService
from src.users.schema import UserCreate, UserUpdate, UserResponse


# Option 1: Regular router + @inject decorator
router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[UserResponse])
@inject  # Add decorator for each endpoint
async def get_users(
    skip: int = 0,
    limit: int = 100,
    service: FromDishka[UserService] = None,
) -> list[UserResponse]:
    """
    Alternative approach without DishkaRoute.
    
    Comparison:
    
    # With DishkaRoute (recommended for most cases)
    router = APIRouter(route_class=DishkaRoute)
    
    @router.get("/")  # No @inject needed
    async def get_users(service: FromDishka[UserService]):
        ...
    
    # With @inject decorator (use when you need control)
    router = APIRouter()  # Regular router
    
    @router.get("/")
    @inject  # Must add decorator
    async def get_users(service: FromDishka[UserService]):
        ...
    """
    return await service.get_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
@inject
async def get_user(
    user_id: int,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """Get user by ID."""
    return await service.get_user(user_id)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@inject
async def create_user(
    user_data: UserCreate,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """Create new user."""
    return await service.create_user(user_data)


@router.patch("/{user_id}", response_model=UserResponse)
@inject
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    service: FromDishka[UserService] = None,
) -> UserResponse:
    """Update user."""
    return await service.update_user(user_id, user_data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_user(
    user_id: int,
    service: FromDishka[UserService] = None,
) -> None:
    """Delete user."""
    await service.delete_user(user_id)


# Option 2: WebSocket example with nested scopes
@router.websocket("/ws/{user_id}")
@inject
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    service: FromDishka[UserService] = None,  # SESSION scope
    container: FromDishka[AsyncContainer] = None,  # Get container for nested requests
):
    """
    WebSocket example showing nested scopes.
    
    - SESSION scope: Lives for the entire WebSocket connection
    - REQUEST scope: Created for each message
    
    This pattern is useful when you need different services
    for the connection lifecycle vs per-message processing.
    """
    await websocket.accept()
    
    # Get user once (SESSION scope)
    user = await service.get_user(user_id)
    await websocket.send_json({"type": "connected", "user": user.model_dump()})
    
    try:
        while True:
            # Wait for message
            data = await websocket.receive_text()
            
            # Create REQUEST scope for message processing
            async with container() as request_container:
                # Get fresh service instance for this message
                msg_service = await request_container.get(UserService)
                
                # Process message with fresh dependencies
                users = await msg_service.get_users()
                await websocket.send_json({
                    "type": "users_list",
                    "count": len(users)
                })
    
    except Exception as e:
        await websocket.close()


# Key Differences Summary:
"""
1. DishkaRoute (Recommended)
   - No @inject decorator needed
   - Cleaner code
   - Use for standard REST endpoints
   
   router = APIRouter(route_class=DishkaRoute)
   
   @router.get("/")
   async def handler(service: FromDishka[Service]):
       pass

2. @inject decorator (Use when needed)
   - More control over route_class
   - Required for WebSockets
   - Can mix with other decorators
   
   router = APIRouter()
   
   @router.get("/")
   @inject
   async def handler(service: FromDishka[Service]):
       pass

Both work the same way - choose based on your needs!
"""
