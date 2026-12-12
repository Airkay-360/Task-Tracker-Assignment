import os
import sqlite3
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.models import Task, TaskRequest
from app.store import TaskStore

ALLOWED_PRIORITIES = {"Low", "Medium", "High", "Urgent", "General"}


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(title="Task Tracker API")

    store = TaskStore(db_path=db_path)

    allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in allowed_origins if origin.strip()],
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        return JSONResponse(
            status_code=400,
            content={"detail": "Invalid request payload. Check title and priority fields."},
        )

    @app.exception_handler(sqlite3.Error)
    async def database_error_handler(request: Request, error: sqlite3.Error):
        return JSONResponse(
            status_code=500,
            content={"detail": "A database error occurred while processing your request."},
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, error: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error."},
        )

    @app.get("/api/hello")
    def hello():
        return {"message": "Hello from the Task Tracker API! Romain!"}

    @app.get("/api/tasks")
    def get_tasks() -> list[Task]:
        return store.find_all()

    @app.post("/api/tasks", status_code=201)
    def create_task(request: TaskRequest) -> Task:
        if not request.title or not request.title.strip():
            raise HTTPException(
                status_code=400, detail="Title cannot be empty or spaces-only"
            )
        priority = getattr(request, "priority", None) or getattr(request, "category", "Medium")
        if priority not in ALLOWED_PRIORITIES:
            raise HTTPException(
                status_code=400,
                detail=f"Priority must be one of: {', '.join(sorted(ALLOWED_PRIORITIES))}",
            )
        return store.add(request)

    return app


app = create_app()