"""
admin/router.py

HTTP routing layer for the admin facade.
Every endpoint here is admin-only, but the previous version never
actually checked the caller's role anywhere in this file. Added the
same _admin_required pattern already used in course/router.py.
"""

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse
from typing import Optional

from . import facade
from .models import (
    UserCreateBody, UserUpdateBody, CourseCreateBody, CourseUpdateBody,
    ClassListingCreateBody, ClassListingUpdateBody,
    ProgramCreateBody, ProgramUpdateBody, OverrideBody
)
from shared.exceptions import NotFoundError, ConflictError, ValidationError, InvalidStateTransitionError

router = APIRouter()


def _admin_required(x_user_role: Optional[str]):
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Admin access required."})
    return None


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------

@router.post("/users", status_code=201)
def create_user(body: UserCreateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.create_user(body.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message})


@router.put("/users/{user_id}")
def update_user(user_id: int, body: UserUpdateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.update_user(user_id, body.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.delete("/users/{user_id}")
def deactivate_user(user_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        facade.deactivate_user(user_id)
        return {"message": "User deactivated."}
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})


# ---------------------------------------------------------------------------
# Courses
# ---------------------------------------------------------------------------

@router.post("/courses", status_code=201)
def create_course(body: CourseCreateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.create_course(body.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.put("/courses/{course_id}")
def update_course(course_id: int, body: CourseUpdateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.update_course(course_id, body.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        facade.delete_course(course_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


# ---------------------------------------------------------------------------
# Class Listings
# ---------------------------------------------------------------------------

@router.post("/class-listings", status_code=201)
def create_class_listing(body: ClassListingCreateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.create_class_listing(body.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.put("/class-listings/{class_listing_id}")
def update_class_listing(class_listing_id: int, body: ClassListingUpdateBody,
                          x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.update_class_listing(class_listing_id, body.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/class-listings/{class_listing_id}", status_code=204)
def delete_class_listing(class_listing_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        facade.delete_class_listing(class_listing_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


# ---------------------------------------------------------------------------
# Programs
# ---------------------------------------------------------------------------

@router.post("/programs", status_code=201)
def create_program(body: ProgramCreateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.create_program(body.model_dump())


@router.put("/programs/{program_id}")
def update_program(program_id: int, body: ProgramUpdateBody, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.update_program(program_id, body.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


# ---------------------------------------------------------------------------
# Enrolment Override
# ---------------------------------------------------------------------------

@router.post("/enrolments/override", status_code=201)
def enrol_override(body: OverrideBody, x_user_id: int = Header(...),
                    x_user_role: Optional[str] = Header(None)):
    """
    admin_id is derived from X-User-ID, never trusted from the request
    body — consistent with the pattern already used in
    enrolment/router.py's own override endpoint.
    """
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.enrol_override(body.student_id, body.class_listing_id, x_user_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


# ---------------------------------------------------------------------------
# Approvals
# ---------------------------------------------------------------------------

@router.get("/grades/pending")
def get_pending_grades(x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.get_pending_grades()


@router.put("/grades/{grade_id}/approve")
def approve_grade(grade_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.approve_grade(grade_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except InvalidStateTransitionError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


# ---------------------------------------------------------------------------
# Approvals & Change Requests
# ---------------------------------------------------------------------------

@router.get("/change-requests/pending")
def get_pending_change_requests(x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.get_pending_change_requests()


@router.put("/change-requests/{request_id}/approve")
def approve_change_request(request_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.approve_change_request(request_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except InvalidStateTransitionError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@router.put("/change-requests/{request_id}/reject")
def reject_change_request(request_id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return facade.reject_change_request(request_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except InvalidStateTransitionError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

@router.get("/reports/enrolment")
def enrolment_report(department: str | None = None, semester: str | None = None,
                      x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.enrolment_report(department, semester)


@router.get("/reports/workload")
def workload_report(semester: str | None = None, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.workload_report(semester)


@router.get("/reports/popularity")
def popularity_report(x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.popularity_report()


@router.get("/reports/capacity")
def capacity_report(threshold: float, department: str | None = None,
                     x_user_role: Optional[str] = Header(None)):
    """
    threshold is now a required query parameter. Previously this endpoint
    never collected a threshold at all, meaning the brief's explicit
    "ClassListings over 90% capacity" use case could not be requested
    through this API no matter what was fixed downstream.
    """
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return facade.capacity_report(threshold, department)


@router.get("/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)
