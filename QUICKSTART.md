# Quick Start

## Installation
```bash
# Already installed
uv add dishka sqlalchemy asyncpg
```

## Create database tables
```python
# Create a migration script or use this helper
# src/create_tables.py
import asyncio
from src.core.database import engine, Base
from src.users.model import User  # Import all models

async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Tables created!")

if __name__ == "__main__":
    asyncio.run(create_tables())
```

## Run the app
```bash
# Development
uvicorn src.main:app --reload

# Or with uv
uv run uvicorn src.main:app --reload
```

## Test the endpoints

### Create a user
```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "johndoe",
    "full_name": "John Doe"
  }'
```

### Get all users
```bash
curl http://localhost:8000/users/
```

### Get specific user
```bash
curl http://localhost:8000/users/1
```

### Update user
```bash
curl -X PATCH http://localhost:8000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"full_name": "John Smith"}'
```

### Delete user
```bash
curl -X DELETE http://localhost:8000/users/1
```

## Interactive API docs
Open http://localhost:8000/docs

---

## Key Files Created

1. **src/providers.py** - Dishka providers (DI configuration)
2. **src/users/model.py** - SQLAlchemy User model
3. **src/users/schema.py** - Pydantic schemas
4. **src/users/repository.py** - Data access layer
5. **src/users/service.py** - Business logic layer
6. **src/users/router.py** - HTTP endpoints
7. **DISHKA_GUIDE.md** - Complete tutorial

## Architecture
```
Request → Router → Service → Repository → Database
           ↓         ↓          ↓
        FromDishka[Service] → UserRepository → AsyncSession
                               (auto-injected by Dishka)
```

## What Dishka Does For You

1. **Automatic dependency injection**: Just type hint what you need
2. **Lifecycle management**: Sessions are created and cleaned up automatically
3. **Scope control**: APP-level configs, REQUEST-level sessions
4. **Clean code**: No `Depends()` boilerplate everywhere
5. **Type safety**: Full IDE autocomplete and type checking
