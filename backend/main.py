"""
backend/main.py

FastAPI application entry point for NexusEnroll.
Creates the app, mounts all module routers, and initialises the database
and event bus subscribers on startup.

Run with:
    uvicorn backend.main:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shared.database import init_db

# Domain module routers
from modules.user.router import router as user_router
from modules.course.router import router as course_router
from modules.enrolment.router import router as enrolment_router
from modules.grading.router import router as grading_router
from modules.notification.router import router as notification_router

# Facade module routers
from modules.student.router import router as student_router
from modules.faculty.router import router as faculty_router
from modules.admin.router import router as admin_router

# Observer registration — importing this module registers all handlers
# on the event bus as a side effect of the import.
import modules.notification.observers  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once on startup before the app starts accepting requests.
    Initialises the database tables and registers event subscribers.
    """
    init_db()
    yield


app = FastAPI(
    title="NexusEnroll",
    description="University Course Enrolment System — SCS 2303 Assignment 3",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Domain module routes
app.include_router(user_router,         prefix="/users",         tags=["Users"])
app.include_router(course_router,       prefix="",               tags=["Courses"])
app.include_router(enrolment_router,    prefix="/enrolments",    tags=["Enrolments"])
app.include_router(grading_router,      prefix="",               tags=["Grading"])
app.include_router(notification_router, prefix="/notifications",  tags=["Notifications"])

# Facade routes (role-based entry points)
app.include_router(student_router,  prefix="/student",  tags=["Student"])
app.include_router(faculty_router,  prefix="/faculty",  tags=["Faculty"])
app.include_router(admin_router,    prefix="/admin",    tags=["Admin"])


@app.get("/health")
def health_check():
    """Quick check that the server is running."""
    return {"status": "ok", "app": "NexusEnroll"}