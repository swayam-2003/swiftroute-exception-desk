import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.deps as deps
from app.api.routes import router
from app.deps import bootstrap_from_csv, get_repository


@asynccontextmanager
async def lifespan(app: FastAPI):
    deps.USE_SQLITE = os.environ.get("SWIFTROUTE_USE_SQLITE", "").lower() in ("1", "true", "yes")
    deps.get_repository.cache_clear()
    repo = get_repository()
    bootstrap_from_csv(repo)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="SwiftRoute Exception Desk API", lifespan=lifespan)
    origins = os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:8080,http://127.0.0.1:8080",
    ).split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in origins],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()