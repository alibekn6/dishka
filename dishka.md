## Dishka quickstart concepts

- Basic pattern: define classes with type hints (`Service`, `DAO`, concrete `DAOImpl`, `SomeClient`) and use a `Provider` to describe how to build them.
- Provider usage example with scopes:  

```python
from dishka import Provider, Scope

service_provider = Provider(scope=Scope.REQUEST)
service_provider.provide(Service)
service_provider.provide(DAOImpl, provides=DAO)
service_provider.provide(SomeClient, scope=Scope.APP)  # override provider scope
```


- Custom `@provide` method example for a connection, with `Scope.REQUEST` and generator teardown:  

```python
from dishka import Provider, provide, Scope

class ConnectionProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def new_connection(self) -> Iterable[Connection]:
        conn = sqlite3.connect(":memory:")
        yield conn
        conn.close()
```


- Creating the main container and entering scopes:  

```python
from dishka import make_container

container = make_container(service_provider, ConnectionProvider())
```

```python
client = container.get(SomeClient)  # APP scoped, same instance each time
client = container.get(SomeClient)
```

```python
with container() as request_container:
    service = request_container.get(Service)
    service = request_container.get(Service)  # same instance within this request

with container() as request_container:
    service = request_container.get(Service)  # new instance for new request
```


- Closing the container when done:  

```python
container.close()
```


- FastAPI integration sketch from quickstart:  

```python
from dishka.integrations.fastapi import (
    FromDishka, inject, setup_dishka,
)

@router.get("/")
@inject
async def index(service: FromDishka[Service]) -> str:
    ...

setup_dishka(container, app)
```


## FastAPI integration details

- Integration imports and helpers:  

```python
from dishka.integrations.fastapi import (
    DishkaRoute,
    FromDishka,
    FastapiProvider,
    inject,
    setup_dishka,
)

from dishka import make_async_container, Provider, provide, Scope
```


- Example provider using `Request` at `Scope.REQUEST`:  

```python
class YourProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def create_x(self, request: Request) -> X:
        ...
```


- Optional router configuration for automatic injection:  

```python
router = APIRouter(route_class=DishkaRoute)
```


- Marking handler parameters for injection with `FromDishka[...]`:  

```python
@router.get("/")
async def endpoint(
    request: str,
    gateway: FromDishka[Gateway],
) -> Response:
    ...
```


- Alternative using `@inject` when not using `DishkaRoute` (or for websockets):  

```python
@router.get("/")
@inject
async def endpoint(
    gateway: FromDishka[Gateway],
) -> ResponseModel:
    ...
```


- Optional `FastapiProvider` when you want `Request`/`WebSocket` in providers:  

```python
container = make_async_container(YourProvider(), FastapiProvider())
```


- Lifespan example to close container on app termination:  

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await app.state.dishka_container.close()

app = FastAPI(lifespan=lifespan)
```


- Final setup call to connect Dishka with FastAPI:  

```python
setup_dishka(container=container, app=app)
```


- WebSocket + scopes example (SESSION and REQUEST):  

```python
@inject
async def get_with_request(
    websocket: WebSocket,
    a: FromDishka[A],  # Scope.SESSION
    container: FromDishka[AsyncContainer],  # SESSION container
) -> None:
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        async with container() as request_container:  # Scope.REQUEST
            b = await request_container.get(B)
```


- Sync container notes: use `inject_sync`, `DishkaSyncRoute`, `make_container`, and normal `with` instead of `async with`.[2]