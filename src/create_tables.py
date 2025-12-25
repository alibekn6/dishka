"""
Create database tables.
Run this once to initialize your database schema.
"""
import asyncio
from src.core.database import engine, Base, check_db_connection
from src.users.model import User  # noqa: F401 - Import all models here


async def create_tables():
    """Create all database tables."""
    print("🔍 Checking database connection...")
    
    if not await check_db_connection():
        print("❌ Failed to connect to database. Check your .env configuration.")
        return
    
    print("📊 Creating database tables...")
    
    async with engine.begin() as conn:
        # Drop all tables (use with caution in production!)
        # await conn.run_sync(Base.metadata.drop_all)
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Database tables created successfully!")
    print("\nCreated tables:")
    print("  - users")


async def drop_tables():
    """Drop all database tables. USE WITH CAUTION!"""
    print("⚠️  WARNING: Dropping all tables...")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    print("✅ All tables dropped.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--drop":
        asyncio.run(drop_tables())
    else:
        asyncio.run(create_tables())
