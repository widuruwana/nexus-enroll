"""
course/logic.py

Business logic for the course module.
No SQL here — all data access goes through the repository files.

Design note: get_course() and get_class_listing() return the shared
entity objects (Course, ClassListing) because enrolment/strategies.py
and grading/logic.py already depend on attribute access like
course.prerequisite_ids and listing.schedule. A separate function,
get_course_detail(), builds the richer nested dict (with class_listings,
resolved prerequisite names, instructor names) that the router/frontend
actually needs.
"""

from shared.entities import Course, ClassListing
from shared.exceptions import NotFoundError, InvalidStateTransitionError, ConflictError

from modules.course import course_repository
from modules.course import class_listing_repository
from modules.course import program_repository
from modules.course import change_request_repository
from modules.course.change_requests import CourseChangeRequest


# ---------------------------------------------------------------------------
# Courses
# ---------------------------------------------------------------------------

def create_course(data: dict) -> dict:
    return course_repository.insert_course(data)


def get_course(course_id: int) -> Course:
    """
    Internal cross-module contract. Returns the Course entity only —
    no nested class_listings. Used by enrolment/strategies.py (prerequisite
    checks) and grading/logic.py (roster course name/number lookups).
    """
    data = course_repository.fetch_course(course_id)
    if data is None:
        raise NotFoundError("Course", course_id)
    return Course(
        id=data["id"], name=data["name"], course_number=data["course_number"],
        department=data["department"], description=data["description"],
        credits=data["credits"], prerequisite_ids=data["prerequisite_ids"]
    )


def get_course_detail(course_id: int) -> dict:
    """
    Rich API response shape for GET /courses/{id}: prerequisites resolved
    to {course_id, course_name} pairs, class_listings with instructor
    names and computed seats_available. Used by the router only.
    """
    data = course_repository.fetch_course(course_id)
    if data is None:
        raise NotFoundError("Course", course_id)

    prereq_names = course_repository.fetch_course_names_by_ids(data["prerequisite_ids"])
    listings = class_listing_repository.fetch_class_listings_with_instructor_for_course(course_id)

    return {
        "id": data["id"],
        "name": data["name"],
        "course_number": data["course_number"],
        "department": data["department"],
        "description": data["description"],
        "credits": data["credits"],
        "prerequisites": [
            {"course_id": cid, "course_name": prereq_names.get(cid, "Unknown")}
            for cid in data["prerequisite_ids"]
        ],
        "class_listings": listings
    }


def update_course(course_id: int, data: dict) -> dict:
    if course_repository.fetch_course(course_id) is None:
        raise NotFoundError("Course", course_id)
    return course_repository.update_course(course_id, data)


def delete_course(course_id: int) -> None:
    if course_repository.fetch_course(course_id) is None:
        raise NotFoundError("Course", course_id)
    if class_listing_repository.fetch_class_listings_for_course(course_id):
        raise ConflictError(
            "Cannot delete a course that still has class listings. "
            "Delete its listings first."
        )
    course_repository.delete_course(course_id)


def search_courses(department=None, course_number=None, keyword=None,
                    instructor_id=None, semester=None) -> list:
    filters = {
        "department": department,
        "course_number": course_number,
        "keyword": keyword,
        "instructor_id": instructor_id,
        "semester": semester
    }
    courses_raw = course_repository.fetch_all_courses(filters)

    results = []
    for c in courses_raw:
        prereq_names = course_repository.fetch_course_names_by_ids(c["prerequisite_ids"])
        listings = class_listing_repository.fetch_class_listings_with_instructor_for_course(c["id"])
        results.append({
            "id": c["id"],
            "name": c["name"],
            "course_number": c["course_number"],
            "department": c["department"],
            "description": c["description"],
            "credits": c["credits"],
            "prerequisites": [
                {"course_id": cid, "course_name": prereq_names.get(cid, "Unknown")}
                for cid in c["prerequisite_ids"]
            ],
            "class_listings": listings
        })
    return results


# ---------------------------------------------------------------------------
# Class Listings
# ---------------------------------------------------------------------------

def create_class_listing(data: dict) -> dict:
    return class_listing_repository.insert_class_listing(data)


def get_class_listing(class_listing_id: int) -> ClassListing:
    """
    Internal cross-module contract. Used by enrolment/logic.py,
    enrolment/strategies.py, grading/logic.py.
    """
    data = class_listing_repository.fetch_class_listing(class_listing_id)
    if data is None:
        raise NotFoundError("ClassListing", class_listing_id)
    return ClassListing(**data)


def update_class_listing(class_listing_id: int, data: dict) -> dict:
    if class_listing_repository.fetch_class_listing(class_listing_id) is None:
        raise NotFoundError("ClassListing", class_listing_id)
    return class_listing_repository.update_class_listing(class_listing_id, data)


def delete_class_listing(class_listing_id: int) -> None:
    if class_listing_repository.fetch_class_listing(class_listing_id) is None:
        raise NotFoundError("ClassListing", class_listing_id)

    from modules.enrolment.repository import get_enrolments_for_class_listing
    if get_enrolments_for_class_listing(class_listing_id):
        raise ConflictError(
            "Cannot delete a class listing that still has enrolment records "
            "(including dropped ones). Remove them first."
        )
    class_listing_repository.delete_class_listing(class_listing_id)


# ---------------------------------------------------------------------------
# Programs
# ---------------------------------------------------------------------------

def create_program(data: dict) -> dict:
    return program_repository.insert_program(data)


def get_program(program_id: int) -> dict:
    program = program_repository.fetch_program(program_id)
    if program is None:
        raise NotFoundError("Program", program_id)
    return program


def get_program_required_course_ids(program_id: int) -> list:
    """
    Used by notification/observers.py to check whether a dropped course
    is required in the student's program before alerting the advisor.
    """
    program = get_program(program_id)
    return program["required_course_ids"]


def update_program(program_id: int, data: dict) -> dict:
    if program_repository.fetch_program(program_id) is None:
        raise NotFoundError("Program", program_id)
    return program_repository.update_program(program_id, data)


def list_programs() -> list:
    return program_repository.fetch_all_programs()


# ---------------------------------------------------------------------------
# Course Change Requests
# ---------------------------------------------------------------------------

def submit_change_request(faculty_id: int, class_listing_id: int,
                          change_type: str, details: str) -> dict:
    data = {
        "faculty_id": faculty_id,
        "class_listing_id": class_listing_id,
        "change_type": change_type,
        "details": details
    }
    return change_request_repository.insert_change_request(data)


def get_pending_change_requests() -> list:
    return change_request_repository.fetch_pending_change_requests()


def approve_change_request(request_id: int) -> dict:
    req_data = change_request_repository.fetch_change_request(request_id)
    if req_data is None:
        raise NotFoundError("CourseChangeRequest", request_id)

    request_obj = CourseChangeRequest(**req_data)
    request_obj.approve()  # raises InvalidStateTransitionError if already Approved

    change_request_repository.update_change_request_status(
        request_id, request_obj.status, request_obj.approved_at
    )
    return change_request_repository.fetch_change_request(request_id)


def reject_change_request(request_id: int) -> dict:
    req_data = change_request_repository.fetch_change_request(request_id)
    if req_data is None:
        raise NotFoundError("CourseChangeRequest", request_id)

    request_obj = CourseChangeRequest(**req_data)
    request_obj.reject()  # raises InvalidStateTransitionError if already Approved/Rejected

    change_request_repository.update_change_request_status(
        request_id, request_obj.status, request_obj.approved_at
    )
    return change_request_repository.fetch_change_request(request_id)