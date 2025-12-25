# FastAPI with Dishka Dependency Injection

A production-ready FastAPI application demonstrating **Dishka** for dependency injection instead of FastAPI's built-in DI system.

## 🎯 Why Dishka?

**FastAPI's built-in DI limitations:**
- Manual `Depends()` everywhere
- Hard to manage complex dependency chains
- Limited lifecycle control
- Testing requires `app.dependency_overrides`

**Dishka benefits:**
- ✅ Clean, boilerplate-free code
- ✅ Automatic dependency resolution
- ✅ Clear scope management (APP, REQUEST, SESSION)
- ✅ Type-safe with full IDE support
- ✅ Better testing with provider swapping

## 📁 Project Structure

```
di/
├── src/
│   ├── core/
│   │   ├── config.py          # Pydantic settings
│   │   └── database.py        # SQLAlchemy setup
│   ├── users/
│   │   ├── model.py          # User SQLAlchemy model
│   │   ├── schema.py         # Pydantic schemas
│   │   ├── repository.py     # Data access layer
│   │   ├── service.py        # Business logic
│   │   └── router.py         # HTTP endpoints
│   ├── providers.py          # Dishka DI configuration ⭐
│   ├── main.py              # FastAPI app setup
│   └── create_tables.py     # DB initialization
├── DISHKA_GUIDE.md          # Complete Dishka tutorial
├── QUICKSTART.md            # Quick setup guide
├── examples_comparison.py   # FastAPI DI vs Dishka
└── .env.example            # Environment template
```

## 🚀 Quick Start

### 1. Install dependencies
```bash
uv add dishka sqlalchemy asyncpg pydantic-settings
```

### 2. Configure database
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 3. Create database tables
```bash
uv run python src/create_tables.py
```

### 4. Run the application
```bash
uv run uvicorn src.main:app --reload
```

### 5. Test it!
Open http://localhost:8000/docs for interactive API documentation.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│  HTTP Request → Router (FromDishka[Service])       │
├─────────────────────────────────────────────────────┤
│  Service (business logic) ← injects Repository     │
├─────────────────────────────────────────────────────┤
│  Repository (data access) ← injects AsyncSession   │
├─────────────────────────────────────────────────────┤
│  Database (PostgreSQL)                             │
└─────────────────────────────────────────────────────┘
```

**Dishka automatically resolves the entire dependency chain!**

## 💡 Key Concepts

### Provider (DI Configuration)
```python
from dishka import Provider, provide, Scope

class AppProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def provide_db(self) -> AsyncIterator[AsyncSession]:
        async with AsyncSessionLocal() as session:
            yield session  # Auto-cleanup after request!
    
    @provide(scope=Scope.REQUEST)
    def provide_service(self, db: AsyncSession) -> UserService:
        return UserService(db)  # Dishka injects db automatically!
```

### Router (Using Dependencies)
```python
from dishka.integrations.fastapi import FromDishka, DishkaRoute

router = APIRouter(route_class=DishkaRoute)

@router.get("/users")
async def get_users(
    service: FromDishka[UserService]  # Clean! Type-safe!
):
    return await service.get_users()
```

### Scopes
- **APP**: Created once (Config, DB Engine, HTTP clients)
- **REQUEST**: Per-request (DB Sessions, Services, Repositories)
- **SESSION**: Per WebSocket connection

## 📚 Learn More

- [DISHKA_GUIDE.md](DISHKA_GUIDE.md) - Complete tutorial with examples
- [QUICKSTART.md](QUICKSTART.md) - Quick setup instructions
- [examples_comparison.py](examples_comparison.py) - FastAPI DI vs Dishka

## 🧪 Testing

```python
from dishka import make_async_container

# Create test provider with mocks
class TestProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def provide_mock_repo(self) -> UserRepository:
        return MockUserRepository()

# Use in tests
container = make_async_container(TestProvider())
setup_dishka(container, app)
# Now all handlers use MockUserRepository!
```

## 📋 API Endpoints

- `GET /users/` - List all users
- `GET /users/{id}` - Get user by ID
- `POST /users/` - Create new user
- `PATCH /users/{id}` - Update user
- `DELETE /users/{id}` - Delete user

## 🎓 What You'll Learn

1. **Dependency Injection**: Professional DI patterns
2. **Clean Architecture**: Repository → Service → Router layers
3. **Lifecycle Management**: APP vs REQUEST scopes
4. **Type Safety**: Full type hints and IDE support
5. **Testing**: Provider-based testing approach

## 🔧 Technologies

- **FastAPI** - Modern web framework
- **Dishka** - Advanced dependency injection
- **SQLAlchemy 2.0** - Async ORM
- **PostgreSQL** - Database (via asyncpg)
- **Pydantic** - Data validation

## 📖 Comparison

| Feature | FastAPI Built-in | Dishka |
|---------|-----------------|--------|
| Syntax | `Depends()` | `FromDishka[T]` |
| Dependency chains | Manual | Automatic |
| Scopes | Limited | APP/REQUEST/SESSION |
| Type safety | Any | Fully typed |
| Testing | Override dict | Provider swap |

## 🎯 Best Practices Implemented

✅ Clean architecture (3-layer: Router/Service/Repository)  
✅ Type hints everywhere  
✅ Automatic session lifecycle management  
✅ Clear separation of concerns  
✅ Production-ready error handling  
✅ Proper async/await patterns  

## 🤝 Contributing

This is a learning project demonstrating middle/senior level FastAPI architecture with Dishka DI.

## 📝 License

MIT
