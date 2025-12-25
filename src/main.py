from contextlib import asynccontextmanager
from fastapi import FastAPI
from dishka import make_async_container
from dishka.integrations.fastapi import FastapiProvider, setup_dishka

from src.providers import AppProvider
from src.users.router import router as users_router


# Create Dishka container with providers
provider = AppProvider()
container = make_async_container(provider, FastapiProvider())


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager.
    Ensures container is properly closed when app shuts down.
    """
    yield
    await app.state.dishka_container.close()


# Create FastAPI app
app = FastAPI(
    title="Dishka DI Example",
    description="FastAPI app with Dishka dependency injection",
    lifespan=lifespan
)

# Setup Dishka integration
setup_dishka(container=container, app=app)

# Include routers
app.include_router(users_router)


