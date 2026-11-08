from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .database import get_database
from .routers import auth, restaurants

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

app = FastAPI(
    title="Restaurant Discovery Platform API",
    description="前后端分离 · 数据库接口层见 app/database/",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(restaurants.router)


@app.on_event("startup")
def on_startup():
    get_database().list_cuisines()


@app.get("/api/health")
def health():
    get_database().list_cuisines()
    return {"status": "ok", "database": "postgresql"}


# 前端静态资源（Vue ESM，无需 npm 构建）
if FRONTEND_DIR.exists():
    app.mount("/src", StaticFiles(directory=FRONTEND_DIR / "src"), name="frontend-src")

    @app.get("/")
    def index():
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/{full_path:path}")
    def spa_fallback(full_path: str):
        # API 与静态文件优先；其余走 SPA
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found.")
        candidate = (FRONTEND_DIR / full_path).resolve()
        if not candidate.is_relative_to(FRONTEND_DIR.resolve()):
            raise HTTPException(status_code=404, detail="File not found.")
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIR / "index.html")
