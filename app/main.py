from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import engine
from .models import Base
from .routers.api import router
from .services.alerts import alert_hub


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="DDAS API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/healthz", tags=["operational"])
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/test", tags=["operational"])
async def test() -> dict[str, str]:
    return {"message": "Backend connected successfully"}


@app.websocket("/api/v1/ws/alerts")
async def duplicate_alerts(websocket: WebSocket) -> None:
    await alert_hub.connect(websocket)
    try:
        while True:
            # Keeps proxies and idle browser connections alive; clients may send ping text.
            await websocket.receive_text()
    except WebSocketDisconnect:
        await alert_hub.disconnect(websocket)