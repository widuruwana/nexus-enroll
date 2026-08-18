"""
backend/modules/enrolment/router.py

FastAPI HTTP endpoints for the enrolment module.
This file only handles HTTP concerns: parsing requests, calling logic,
catching exceptions, and returning responses.
No business logic here.

Identity model: student_id is always derived from the X-User-ID header,
never trusted from a request body or URL path parameter, on every
endpoint here. This module is mounted directly (not only reachable
through the student facade), so this router must enforce the same
identity rules the facade enforces — trusting the facade alone left
this module's own routes open to spoofing a student's identity.
"""

from fastapi import APIRouter, Header
from typing import Optional

from shared.exceptions import ValidationError, ConflictError, NotFoundError, ForbiddenError
from modules.enrolment.models import EnrolRequest, OverrideRequest
from modules.enrolment import logic
from fastapi.responses import JSONResponse

router = APIRouter()


def _require_user_id(x_user_id: Optional[str]):
    """
    Parses X-User-ID into an int, or returns a 401 JSONResponse if it's
    missing or not a valid integer. Every endpoint that needs to know
    who the caller is calls this first.
    """
    try:
        return int(x_user_id) if x_user_id is not None else None
    except ValueError:
        return None


@router.post("", status_code=201)
def enrol(
    body: EnrolRequest,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Enrol a student into a ClassListing.
    student_id is derived from X-User-ID, never trusted from the request
    body — previously EnrolRequest included student_id directly, letting
    any caller enrol as any student.
    Runs the full validation strategy chain (PrerequisiteCheck, TimeConflictCheck, CapacityCheck).
    Returns status="enrolled" or status="waitlisted" depending on capacity.
    """
    student_id = _require_user_id(x_user_id)
    if student_id is None:
        return JSONResponse(status_code=401, content={"error": "Missing or invalid X-User-ID header."})

    try:
        result = logic.enrol(student_id, body.class_listing_id)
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
    Admin role required. admin_id is derived from X-User-ID, never
    trusted from the request body.
    """
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Only admins can override enrolment rules."})

    admin_id = _require_user_id(x_user_id)
    if admin_id is None:
        return JSONResponse(status_code=401, content={"error": "Missing or invalid X-User-ID header."})

    try:
        result = logic.enrol_override(body.student_id, body.class_listing_id, admin_id)
        return JSONResponse(status_code=201, content=result)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.delete("/{enrolment_id}", status_code=200)
def drop(
    enrolment_id: int,
    x_user_id: Optional[str] = Header(None),
    x_user_role: Optional[str] = Header(None)
):
    """
    Drop a student from a ClassListing.
    Verifies the caller owns the enrolment (or is an admin) before
    dropping it — previously this endpoint had no ownership check at
    all, letting any caller drop any enrolment by id.
    Runs as a single SQLite transaction.
    Automatically promotes the next waitlisted student if one exists.
    """
    caller_id = _require_user_id(x_user_id)
    if caller_id is None:
        return JSONResponse(status_code=401, content={"error": "Missing or invalid X-User-ID header."})

    try:
        enrolment = logic.get_enrolment_by_id(enrolment_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})

    if x_user_role != "admin" and enrolment["student_id"] != caller_id:
        return JSONResponse(status_code=403, content={"error": "You can only drop your own enrolments."})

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
    Only the student themselves or an admin may view it — previously
    student_id was a bare path parameter with no check that the caller
    was that student, letting anyone view anyone else's schedule.
    """
    caller_id = _require_user_id(x_user_id)
    if caller_id is None:
        return JSONResponse(status_code=401, content={"error": "Missing or invalid X-User-ID header."})

    if x_user_role != "admin" and caller_id != student_id:
        return JSONResponse(status_code=403, content={"error": "You can only view your own schedule."})

    try:
        schedule = logic.get_student_schedule(student_id)
        return JSONResponse(status_code=200, content={
            "student_id": student_id,
            "enrolments": schedule
        })
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    