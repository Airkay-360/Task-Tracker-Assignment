# Campus Task Tracker — Full-Stack Application (Module 3 Exam One)
**Author:** Romain Domingo Kondja Bolo

## Overview
A production-ready full-stack Task Tracker built with **Python (FastAPI)**, **SQLite**, **React (Vite)**, and **Docker Compose**. The application supports persistent task creation and retrieval, strict input validation, structured backend and frontend error handling, isolated automated testing, and containerized deployment configuration.

---

## Project Structure
- `app/main.py` — FastAPI routes, CORS configuration, request validation, and global exception handlers
- `app/store.py` — `TaskStore` SQLite data access layer using parameterized queries
- `app/models.py` — Pydantic request and response schemas (`TaskRequest`, `Task`)
- `app/schema.sql` — SQLite table definition and constraints
- `frontend/` — React frontend consuming `/api/tasks` with validation, error, and offline-server states
- `tests/` — Isolated `pytest` unit and API integration tests
- `Dockerfile` & `compose.yaml` — Container build and persistent volume configuration

---

## Running Locally

### 1. Start the FastAPI Backend
From the project root (`module3-python-ideas-starter`):
```powershell
uvicorn app.main:app --reload --port 8080