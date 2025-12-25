"""
Dishka Providers - Define how dependencies are created and their lifecycles.

Scopes:
- APP: Created once for the entire application lifetime (singletons)
- REQUEST: Created once per request, disposed after request completes
- SESSION: For WebSocket connections
"""

from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from dishka import Provider, provide, Scope

from src.core.config import Config
from src.core.database import engine, AsyncSessionLocal
from src.users.repository import UserRepository
from src.users.service import UserService


class AppProvider(Provider):
    """
    Main provider for application dependencies.
    
    This replaces FastAPI's Depends() with a more powerful DI system:
    - Automatic lifecycle management (creation & cleanup)
    - Clear scope definitions
    - Type-safe dependency resolution
    - Better testability
    """
    
    # APP scope - created once and reused throughout app lifetime
    @provide(scope=Scope.APP)
    def provide_config(self) -> Config:
        """
        Provide application configuration.
        APP scope means this Config instance is created once and shared.
        """
        return Config()
    
    @provide(scope=Scope.APP)
    def provide_engine(self) -> AsyncEngine:
        """
        Provide SQLAlchemy engine.
        APP scope - one engine for the entire application.
        """
        return engine
    
    # REQUEST scope - created fresh for each request, cleaned up after
    @provide(scope=Scope.REQUEST)
    async def provide_db_session(self) -> AsyncIterator[AsyncSession]:
        """
        Provide database session for each request.
        
        Key differences from FastAPI's Depends:
        1. Generator with yield = automatic cleanup (like contextmanager)
        2. Scope.REQUEST ensures new session per request
        3. No need to manually call it in every endpoint
        4. Automatic rollback on errors
        
        Compare to FastAPI way:
        ```python
        async def get_db():
            async with AsyncSessionLocal() as session:
                try:
                    yield session
                    await session.commit()
                except:
                    await session.rollback()
                    raise
        
        @app.get("/users")
        def get_users(db: AsyncSession = Depends(get_db)):  # Manual Depends
            ...
        ```
        
        With Dishka, you just type hint in your service/handler.
        """
        async with AsyncSessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
    
    # Repositories and Services - also REQUEST scoped
    # Dishka automatically injects their dependencies
    
    @provide(scope=Scope.REQUEST)
    def provide_user_repository(self, db: AsyncSession) -> UserRepository:
        """
        Provide UserRepository.
        Dishka sees that UserRepository needs AsyncSession,
        and automatically provides it from provide_db_session().
        """
        return UserRepository(db)
    
    @provide(scope=Scope.REQUEST)
    def provide_user_service(self, repository: UserRepository) -> UserService:
        """
        Provide UserService.
        Dependency chain: UserService -> UserRepository -> AsyncSession
        Dishka handles all of this automatically!
        """
        return UserService(repository)
