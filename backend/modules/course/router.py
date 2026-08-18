"""
course/router.py

HTTP routing layer for the course module.
Receives requests, calls logic.py, returns responses.
No business logic here — only HTTP handling and exception mapping.
"""

from fastapi import APIRouter, Header
from typing import Optional
from fastapi.responses import JSONResponse

from modules.course import logic, reporting
from modules.course.models import (
    CourseCreate, CourseUpdate, ClassListingCreate, ClassListingUpdate,
    ProgramCreate, ProgramUpdate, ChangeRequestCreate
)
from shared.exceptions import NotFoundError, ConflictError, InvalidStateTransitionError

router = APIRouter(tags=["Course Module"])


def _admin_required(x_user_role: Optional[str]):
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Admin access required."})
    return None


# ---------------------------------------------------------------------------
# Courses
# ---------------------------------------------------------------------------

@router.get("/courses")
def search_courses(
    department: Optional[str] = None,
    course_number: Optional[str] = None,
    keyword: Optional[str] = None,
    instructor_id: Optional[int] = None,
    semester: Optional[str] = None
):
    return logic.search_courses(department, course_number, keyword, instructor_id, semester)


@router.get("/courses/{id}")
def get_course(id: int):
    try:
        return logic.get_course_detail(id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.post("/courses", status_code=201)
def create_course(data: CourseCreate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.create_course(data.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.put("/courses/{id}")
def update_course(id: int, data: CourseUpdate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.update_course(id, data.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/courses/{id}", status_code=204)
def delete_course(id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        logic.delete_course(id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


# ---------------------------------------------------------------------------
# Class Listings
# ---------------------------------------------------------------------------

@router.post("/class-listings", status_code=201)
def create_class_listing(data: ClassListingCreate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.create_class_listing(data.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.put("/class-listings/{id}")
def update_class_listing(id: int, data: ClassListingUpdate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.update_class_listing(id, data.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.delete("/class-listings/{id}", status_code=204)
def delete_class_listing(id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        logic.delete_class_listing(id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


# ---------------------------------------------------------------------------
# Programs
# ---------------------------------------------------------------------------

@router.get("/programs")
def list_programs():
    return logic.list_programs()


@router.post("/programs", status_code=201)
def create_program(data: ProgramCreate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return logic.create_program(data.model_dump())


@router.put("/programs/{id}")
def update_program(id: int, data: ProgramUpdate, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.update_program(id, data.model_dump(exclude_unset=True))
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


# ---------------------------------------------------------------------------
# Course Change Requests
# ---------------------------------------------------------------------------

@router.post("/course-change-requests", status_code=201)
def submit_change_request(data: ChangeRequestCreate):
    return logic.submit_change_request(
        data.faculty_id, data.class_listing_id, data.change_type, data.details
    )


@router.put("/course-change-requests/{id}/approve")
def approve_change_request(id: int, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    try:
        return logic.approve_change_request(id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except InvalidStateTransitionError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

@router.get("/reports/enrolment")
def enrolment_report(department: Optional[str] = None, semester: Optional[str] = None,
                      x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return reporting.enrolment_report(department, semester)


@router.get("/reports/workload")
def workload_report(semester: Optional[str] = None, x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return reporting.workload_report(semester)


@router.get("/reports/popularity")
def popularity_report(x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return reporting.popularity_report()


@router.get("/reports/capacity")
def capacity_report(threshold: float, department: Optional[str] = None,
                     x_user_role: Optional[str] = Header(None)):
    denied = _admin_required(x_user_role)
    if denied:
        return denied
    return reporting.capacity_report(threshold, department)
