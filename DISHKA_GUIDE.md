# Dishka vs FastAPI Built-in DI - Complete Guide

## 🎯 Why Use Dishka?

### FastAPI's Built-in DI Issues:
1. **Boilerplate**: Need `Depends()` everywhere
2. **Manual wiring**: You manage the dependency chain
3. **Testing**: Harder to override dependencies
4. **Scoping**: Limited lifecycle control
5. **Type safety**: Depends returns Any

### Dishka Benefits:
1. ✅ **Clean code**: No `Depends()` boilerplate
2. ✅ **Automatic resolution**: Dishka handles dependency trees
3. ✅ **Better testing**: Easy to mock/override
4. ✅ **Clear scopes**: APP, REQUEST, SESSION
5. ✅ **Type-safe**: Full IDE support

---

## 📚 Core Concepts

### 1. **Scopes** - Lifecycle Management

```python
from dishka import Scope

# APP scope - created once, lives for entire app lifetime
# Example: Config, Database Engine, External API clients
Scope.APP

# REQUEST scope - created per request, disposed after
# Example: DB Session, Request-specific services
Scope.REQUEST

# SESSION scope - for WebSocket connections
Scope.SESSION
```

### 2. **Provider** - How to Build Dependencies

```python
from dishka import Provider, provide, Scope

class AppProvider(Provider):
    # Method 1: Simple function
    @provide(scope=Scope.APP)
    def provide_config(self) -> Config:
        return Config()
    
    # Method 2: Generator for cleanup
    @provide(scope=Scope.REQUEST)
    async def provide_db(self) -> AsyncIterator[AsyncSession]:
        async with AsyncSessionLocal() as session:
            yield session  # Automatic cleanup after request!
            await session.close()
    
    # Method 3: Auto-wire dependencies
    @provide(scope=Scope.REQUEST)
    def provide_service(self, db: AsyncSession) -> UserService:
        # Dishka sees 'db: AsyncSession' and injects it automatically!
        return UserService(db)
```

### 3. **Container** - The DI Container

```python
from dishka import make_async_container

# Create container with your providers
container = make_async_container(
    AppProvider(),
    FastapiProvider()  # Needed for Request/Response access
)

# Manual usage (not needed in FastAPI handlers)
async with container() as request_container:
    service = await request_container.get(UserService)
```

---

## 🔄 Migration Guide: FastAPI → Dishka

### Example 1: Basic Dependency

#### ❌ FastAPI Way
```python
# dependencies.py
async def get_db():
    async with AsyncSessionLocal() as db:
        yield db

# router.py
from fastapi import Depends

@router.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    return result.scalars().all()
```

#### ✅ Dishka Way
```python
# providers.py
class AppProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def provide_db(self) -> AsyncIterator[AsyncSession]:
        async with AsyncSessionLocal() as db:
            yield db

# router.py
from dishka.integrations.fastapi import FromDishka, DishkaRoute

router = APIRouter(route_class=DishkaRoute)

@router.get("/users")
async def get_users(db: FromDishka[AsyncSession]):
    result = await db.execute(select(User))
    return result.scalars().all()
```

**Benefits**: No `Depends()`, cleaner code, type-safe!

---

### Example 2: Nested Dependencies

#### ❌ FastAPI Way
```python
# repository.py
class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

# service.py
class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

# router.py
def get_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

def get_service(repo: UserRepository = Depends(get_repo)) -> UserService:
    return UserService(repo)

@router.get("/users")
async def get_users(service: UserService = Depends(get_service)):
    return await service.get_all()
```

**Problems**: 
- Manual dependency chain
- Lots of factory functions
- Hard to test

#### ✅ Dishka Way
```python
# providers.py
class AppProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def provide_db(self) -> AsyncIterator[AsyncSession]:
        async with AsyncSessionLocal() as db:
            yield db
    
    @provide(scope=Scope.REQUEST)
    def provide_repo(self, db: AsyncSession) -> UserRepository:
        return UserRepository(db)  # Dishka injects db!
    
    @provide(scope=Scope.REQUEST)
    def provide_service(self, repo: UserRepository) -> UserService:
        return UserService(repo)  # Dishka injects repo!

# router.py
router = APIRouter(route_class=DishkaRoute)

@router.get("/users")
async def get_users(service: FromDishka[UserService]):
    return await service.get_all()
```

**Benefits**: 
- Automatic dependency resolution
- Dishka handles: Service → Repository → AsyncSession
- Just type hint what you need!

---

## 🏗️ Architecture Pattern

### Clean Architecture with Dishka

```
┌─────────────────────────────────────┐
│          Router (HTTP)              │  ← FromDishka[Service]
├─────────────────────────────────────┤
│       Service (Business Logic)      │  ← Injected Repository
├─────────────────────────────────────┤
│    Repository (Data Access)         │  ← Injected AsyncSession
├─────────────────────────────────────┤
│      Database (Infrastructure)      │
└─────────────────────────────────────┘
```

Each layer only knows about the layer below it. Dishka wires everything!

---

## 🧪 Testing with Dishka

### Override Dependencies for Tests

```python
import pytest
from dishka import make_async_container
from httpx import AsyncClient

# Mock repository
class MockUserRepository:
    async def get_all(self):
        return [User(id=1, email="test@test.com")]

# Test provider
class TestProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def provide_mock_repo(self) -> UserRepository:
        return MockUserRepository()

@pytest.fixture
async def test_app():
    # Create container with test provider
    container = make_async_container(TestProvider())
    
    app = FastAPI()
    setup_dishka(container, app)
    app.include_router(users_router)
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    await container.close()

async def test_get_users(test_app):
    response = await test_app.get("/users")
    assert response.status_code == 200
```

---

## 🎨 Best Practices

### 1. **One Provider per Module** (recommended)
```python
# src/users/providers.py
class UsersProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def provide_user_repo(self, db: AsyncSession) -> UserRepository:
        return UserRepository(db)
    
    @provide(scope=Scope.REQUEST)
    def provide_user_service(self, repo: UserRepository) -> UserService:
        return UserService(repo)

# src/posts/providers.py
class PostsProvider(Provider):
    # ... similar structure

# src/main.py
container = make_async_container(
    DatabaseProvider(),
    UsersProvider(),
    PostsProvider(),
    FastapiProvider()
)
```

### 2. **Use DishkaRoute for Automatic Injection**
```python
# Recommended
router = APIRouter(route_class=DishkaRoute)

@router.get("/users")
async def get_users(service: FromDishka[UserService]):
    pass  # No @inject needed!
```

### 3. **Generators for Cleanup**
```python
@provide(scope=Scope.REQUEST)
async def provide_redis(self) -> AsyncIterator[Redis]:
    client = await Redis.from_url("redis://localhost")
    try:
        yield client  # Use in request
    finally:
        await client.close()  # Automatic cleanup!
```

### 4. **Type Hints are Everything**
```python
# Dishka uses type hints to resolve dependencies
def provide_service(
    self,
    db: AsyncSession,      # ← Dishka looks for AsyncSession provider
    config: Config,         # ← Dishka looks for Config provider
    cache: Redis            # ← Dishka looks for Redis provider
) -> UserService:
    return UserService(db, config, cache)
```

---

## 🚀 Common Patterns

### Pattern 1: Multiple Database Connections
```python
class DatabaseProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_primary_engine(self) -> AsyncEngine:
        return create_async_engine(config.primary_db_url)
    
    @provide(scope=Scope.APP)
    def provide_replica_engine(self) -> AsyncEngine:
        return create_async_engine(config.replica_db_url)
    
    @provide(scope=Scope.REQUEST)
    async def provide_primary_session(
        self, 
        engine: AsyncEngine
    ) -> AsyncIterator[AsyncSession]:
        async with AsyncSession(engine) as session:
            yield session
```

### Pattern 2: External API Clients
```python
class ExternalProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_http_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=30.0)
    
    @provide(scope=Scope.APP)
    def provide_stripe_client(self, config: Config) -> stripe.StripeClient:
        return stripe.StripeClient(api_key=config.stripe_key)
```

### Pattern 3: Request Context
```python
from fastapi import Request

class RequestProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def provide_user_id(self, request: Request) -> str | None:
        # Extract from JWT token
        token = request.headers.get("Authorization")
        return decode_token(token).user_id if token else None
```

---

## 📊 Comparison Summary

| Feature | FastAPI Built-in | Dishka |
|---------|-----------------|--------|
| Boilerplate | `Depends()` everywhere | Clean type hints |
| Dependency chain | Manual wiring | Automatic |
| Scopes | Limited | APP, REQUEST, SESSION |
| Testing | Override via app.dependency_overrides | Provider swapping |
| Type safety | Returns Any | Fully typed |
| Cleanup | Manual try/finally | Automatic with generators |
| Learning curve | Easy | Medium |

---

## 💡 Quick Tips

1. **When to use APP scope**: Config, DB Engine, HTTP clients
2. **When to use REQUEST scope**: DB Sessions, Services, Repositories
3. **Always use generators for cleanup**: DB sessions, connections, file handles
4. **Provider method naming**: Use `provide_*` prefix for clarity
5. **Testing**: Create separate test providers instead of mocking

---

## 🔍 Debugging Tips

### See what Dishka resolves:
```python
# In your handler
@router.get("/debug")
async def debug(container: FromDishka[AsyncContainer]):
    # Container shows what's available in current scope
    print(container)
```

### Check provider registration:
```python
container = make_async_container(AppProvider())
print(container._providers)  # See all registered providers
```

---

## 🎓 Summary

**Use FastAPI's built-in DI when:**
- Simple project with few dependencies
- Learning FastAPI basics
- Team unfamiliar with advanced DI

**Use Dishka when:**
- Complex projects with many services
- Need proper lifecycle management
- Want clean, maintainable code
- Better testing capabilities
- Team comfortable with DI patterns

**Your current setup is production-ready!** ✅
