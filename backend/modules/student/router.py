"""
student/router.py

HTTP routing layer for the student facade.
student_id is always derived from the X-User-ID header, never trusted
from the request body — previously enrol_student trusted a client-supplied
studentId, letting any caller enrol as any other student.
"""

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse
from typing import Optional

from . import facade
from .models import EnrolBody
from shared.exceptions import ValidationError, ConflictError, NotFoundError, ForbiddenError

router = APIRouter()


@router.get("/courses")
def browse_courses(department: str | None = None, course_number: str | None = None,
                    keyword: str | None = None, instructor_id: int | None = None,
                    semester: str | None = None):
    return facade.browse_courses(department, course_number, keyword, instructor_id, semester)


@router.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    try:
        return facade.get_course_detail_view(course_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.post("/enrolments", status_code=201)
def enrol_student(body: EnrolBody, x_user_id: int = Header(...)):
    try:
        return facade.enrol_student(x_user_id, body.class_listing_id)
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/enrolments/{enrolment_id}")
def drop_class(enrolment_id: int, x_user_id: int = Header(...)):
    try:
        return facade.drop_class(x_user_id, enrolment_id)
    except ForbiddenError as e:
        return JSONResponse(status_code=403, content={"error": e.message})
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})


@router.get("/schedule")
def get_schedule(x_user_id: int = Header(...)):
    """
    Previously returned the bare list from facade.get_schedule() directly,
    e.g. [{...}, {...}]. student.js expects {"student_id": ..., "enrolments": [...]}
    — calling data.enrolments.forEach() on a bare array is undefined,
    which throws immediately and silently, since this call happens on
    page load with no surrounding try/catch anywhere in the frontend.
    Also had no error handling at all, unlike every other endpoint here.
    """
    try:
        schedule = facade.get_schedule(x_user_id)
        return {"student_id": x_user_id, "enrolments": schedule}
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.get("/progress")
def get_academic_progress(x_user_id: int = Header(...)):
    try:
        return facade.get_academic_progress(x_user_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message})


@router.get("/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)
