"""
backend/modules/enrolment/router.py

FastAPI HTTP endpoints for the enrolment module.
This file only handles HTTP concerns: parsing requests, calling logic,
catching exceptions, and returning responses.
No business logic here.
"""

from fastapi import APIRouter, Header
from typing import Optional

from shared.exceptions import ValidationError, ConflictError, NotFoundError, ForbiddenError
from modules.enrolment.models import (
    EnrolRequest, OverrideRequest,
    EnrolResponse, DropResponse, ScheduleResponse, ScheduleItem
)
from modules.enrolment import logic
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post("", status_code=201)
def enrol(
    body: EnrolRequest,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Enrol a student into a ClassListing.
    Runs the full validation strategy chain (PrerequisiteCheck, TimeConflictCheck, CapacityCheck).
    Returns status="enrolled" or status="waitlisted" depending on capacity.
    """
    try:
        result = logic.enrol(body.student_id, body.class_listing_id)
        return JSONResponse(status_code=201, content=result)
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.post("/override", status_code=201)
def enrol_override(
    body: OverrideRequest,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Admin force-adds a student into a ClassListing.
    Bypasses all validation strategies.
    Admin role required.
    """
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Only admins can override enrolment rules."})

    try:
        admin_id = int(x_user_id) if x_user_id is not None else None
    except ValueError:
        admin_id = None

    if admin_id is None:
        return JSONResponse(status_code=401, content={"error": "Missing or invalid X-User-Id header."})

    try:
        result = logic.enrol_override(body.student_id, body.class_listing_id, admin_id)
        return JSONResponse(status_code=201, content=result)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/{enrolment_id}", status_code=200)
def drop(
    enrolment_id: int,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Drop a student from a ClassListing.
    Runs as a single SQLite transaction.
    Automatically promotes the next waitlisted student if one exists.
    """
    try:
        result = logic.drop(enrolment_id)
        return JSONResponse(status_code=200, content=result)
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.get("/student/{student_id}", status_code=200)
def get_schedule(
    student_id: int,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Get all enrolments for a student (current, waitlisted, and past).
    Used to build the student's schedule view.
    """
    try:
        schedule = logic.get_student_schedule(student_id)
        return JSONResponse(status_code=200, content={
            "student_id": student_id,
            "enrolments": schedule
        })
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})