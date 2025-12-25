"""
Side-by-side comparison: FastAPI built-in DI vs Dishka

This file shows the SAME functionality implemented both ways.
Run through this to understand the differences!
"""

# ============================================================================
# APPROACH 1: FastAPI Built-in Dependency Injection
# ============================================================================

"""
# dependencies.py (FastAPI way)
from sqlalchemy.ext.asyncio import AsyncSession

async def get_db() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except:
            await session.rollback()
            raise

# repository.py (FastAPI way)
class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(self):
        result = await self.db.execute(select(User))
        return result.scalars().all()

# You need to create factory functions for each dependency!
def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

# service.py (FastAPI way)
class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
    
    async def get_users(self):
        return await self.repository.get_all()

def get_user_service(
    repository: UserRepository = Depends(get_user_repository)
) -> UserService:
    return UserService(repository)

# router.py (FastAPI way)
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/users")

@router.get("/")
async def get_users(
    service: UserService = Depends(get_user_service)  # Manual Depends!
):
    return await service.get_users()

# Problems with this approach:
# 1. Lots of factory functions (get_user_repository, get_user_service)
# 2. Manual dependency wiring with Depends() everywhere
# 3. Hard to see the full dependency tree
# 4. Testing requires app.dependency_overrides
# 5. Depends() returns Any - no type safety
"""

# ============================================================================
# APPROACH 2: Dishka Dependency Injection (What we use)
# ============================================================================

"""
# providers.py (Dishka way)
from dishka import Provider, provide, Scope
from collections.abc import AsyncIterator

class AppProvider(Provider):
    # Database session - REQUEST scope (created per request, auto-cleanup)
    @provide(scope=Scope.REQUEST)
    async def provide_db(self) -> AsyncIterator[AsyncSession]:
        async with AsyncSessionLocal() as session:
            try:
                yield session
                await session.commit()
            except:
                await session.rollback()
                raise
    
    # Repository - Dishka sees it needs AsyncSession, injects automatically!
    @provide(scope=Scope.REQUEST)
    def provide_user_repository(self, db: AsyncSession) -> UserRepository:
        return UserRepository(db)
    
    # Service - Dishka sees it needs UserRepository, injects automatically!
    @provide(scope=Scope.REQUEST)
    def provide_user_service(self, repository: UserRepository) -> UserService:
        return UserService(repository)

# repository.py (Dishka way - same as FastAPI!)
class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(self):
        result = await self.db.execute(select(User))
        return result.scalars().all()

# service.py (Dishka way - same as FastAPI!)
class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository
    
    async def get_users(self):
        return await self.repository.get_all()

# router.py (Dishka way)
from dishka.integrations.fastapi import FromDishka, DishkaRoute

router = APIRouter(prefix="/users", route_class=DishkaRoute)

@router.get("/")
async def get_users(
    service: FromDishka[UserService]  # Clean! Type-safe!
):
    return await service.get_users()

# Benefits:
# ✅ No factory functions needed
# ✅ No manual Depends() everywhere
# ✅ Automatic dependency resolution (Service -> Repo -> Session)
# ✅ Clear scope definitions (APP vs REQUEST)
# ✅ Type-safe with full IDE support
# ✅ Easy to test with provider swapping
"""

# ============================================================================
# REAL EXAMPLE: How Dependencies Flow in Dishka
# ============================================================================

"""
When a request comes to: GET /users/

1. Dishka sees: handler needs FromDishka[UserService]
2. Dishka checks: provide_user_service needs UserRepository
3. Dishka checks: provide_user_repository needs AsyncSession
4. Dishka checks: provide_db provides AsyncSession

Dishka builds the chain:
provide_db() → provide_user_repository(db) → provide_user_service(repo) → handler

After request:
- Dishka calls cleanup (yield in provide_db)
- Session committed and closed automatically
- All REQUEST-scoped objects destroyed
"""

# ============================================================================
# TESTING: Comparison
# ============================================================================

"""
# FastAPI way - using app.dependency_overrides
from fastapi.testclient import TestClient

def mock_get_db():
    # Mock implementation
    yield mock_db

app.dependency_overrides[get_db] = mock_get_db
client = TestClient(app)
response = client.get("/users")

# Dishka way - swap provider
from dishka import make_async_container

class TestProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def provide_mock_repo(self) -> UserRepository:
        return MockUserRepository()

container = make_async_container(TestProvider(), FastapiProvider())
setup_dishka(container, app)
# Now all handlers get MockUserRepository!
"""

# ============================================================================
# KEY TAKEAWAYS
# ============================================================================

"""
Use Dishka when:
✅ You have complex dependency chains
✅ You want clean, maintainable code
✅ You need proper lifecycle management (APP vs REQUEST scopes)
✅ You want better testing with provider swapping
✅ Team is comfortable with DI concepts

Stick with FastAPI built-in when:
✅ Simple project with few dependencies
✅ Learning FastAPI basics
✅ Quick prototypes
"""

print(__doc__)
