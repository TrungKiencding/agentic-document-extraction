from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.documents import router as document_router
from app.config.settings import get_settings
from app.core.database import Base, engine
from app.core.logging import setup_logging

settings = get_settings()
setup_logging()
frontend_dir = settings.base_dir / "frontend"

app = FastAPI(title=settings.app_name, version="1.0.0")
app.include_router(document_router, prefix=settings.api_prefix)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
if frontend_dir.exists():
    app.mount("/frontend", StaticFiles(directory=str(frontend_dir)), name="frontend")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/")
def ui() -> FileResponse:
    if frontend_dir.exists():
        return FileResponse(str(frontend_dir / "index.html"))
    return FileResponse("app/static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
