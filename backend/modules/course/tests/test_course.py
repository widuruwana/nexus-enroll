"""
course/tests/test_course.py

Unit tests for the course module.
Uses a real database (not mocked), same pattern as test_user.py, since
the course module has no cross-module dependencies to stub — it is a
module other modules call into, not the other way around.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from shared.database import init_db, get_db
from shared.exceptions import NotFoundError, InvalidStateTransitionError
from shared.entities import Course, ClassListing
from modules.course import logic


@pytest.fixture(autouse=True)
def setup_database():
    init_db()
    yield
    with get_db() as conn:
        conn.execute("DELETE FROM course_change_requests")
        conn.execute("DELETE FROM class_listings")
        conn.execute("DELETE FROM courses")
        conn.execute("DELETE FROM programs")
        conn.execute("DELETE FROM users")
        conn.commit()


def _create_instructor(name="Prof Silva", email="silva@test.com"):
    """Direct insert — course tests stay independent of the user module's own logic."""
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO users (name, email, role) VALUES (?, ?, 'faculty')",
            (name, email)
        )
        conn.commit()
        return cursor.lastrowid


# ---------------------------------------------------------------------------
# Course CRUD
# ---------------------------------------------------------------------------

def test_create_course():
    course = logic.create_course({
        "name": "Software Architecture",
        "course_number": "SCS2303",
        "department": "CS",
        "description": "Design patterns and architecture",
        "credits": 3,
        "prerequisite_ids": []
    })

    assert course["name"] == "Software Architecture"
    assert course["prerequisite_ids"] == []


def test_create_course_with_prerequisites():
    prereq = logic.create_course({
        "name": "Intro to Programming", "course_number": "CS101",
        "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []
    })
    course = logic.create_course({
        "name": "Software Architecture", "course_number": "SCS2303",
        "department": "CS", "description": "", "credits": 3,
        "prerequisite_ids": [prereq["id"]]
    })

    assert course["prerequisite_ids"] == [prereq["id"]]


def test_get_course_returns_entity_not_dict():
    """
    get_course() is the internal cross-module contract used by
    enrolment/strategies.py and grading/logic.py. Must return the
    Course entity (dot-access), not a dict.
    """
    created = logic.create_course({
        "name": "Software Architecture", "course_number": "SCS2303",
        "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []
    })

    course = logic.get_course(created["id"])

    assert isinstance(course, Course)
    assert course.name == "Software Architecture"
    assert course.prerequisite_ids == []


def test_get_course_nonexistent_raises_not_found():
    with pytest.raises(NotFoundError):
        logic.get_course(999)


def test_get_course_detail_resolves_prerequisite_names():
    prereq = logic.create_course({
        "name": "Intro to Programming", "course_number": "CS101",
        "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []
    })
    course = logic.create_course({
        "name": "Software Architecture", "course_number": "SCS2303",
        "department": "CS", "description": "", "credits": 3,
        "prerequisite_ids": [prereq["id"]]
    })

    detail = logic.get_course_detail(course["id"])

    assert len(detail["prerequisites"]) == 1
    assert detail["prerequisites"][0]["course_name"] == "Intro to Programming"
    assert detail["class_listings"] == []


def test_update_course_changes_fields():
    course = logic.create_course({
        "name": "Old Name", "course_number": "CS999",
        "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []
    })

    updated = logic.update_course(course["id"], {"name": "New Name", "credits": None,
                                                   "course_number": None, "department": None,
                                                   "description": None, "prerequisite_ids": None})

    assert updated["name"] == "New Name"


def test_update_nonexistent_course_raises_not_found():
    with pytest.raises(NotFoundError):
        logic.update_course(999, {"name": "X"})


def test_delete_course():
    course = logic.create_course({
        "name": "Temp Course", "course_number": "CS000",
        "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []
    })
    logic.delete_course(course["id"])

    with pytest.raises(NotFoundError):
        logic.get_course(course["id"])


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def test_search_courses_by_department():
    logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                          "department": "CS", "description": "", "credits": 3, "prerequisite_ids": []})
    logic.create_course({"name": "Macroeconomics", "course_number": "ECO101",
                          "department": "Business", "description": "", "credits": 3, "prerequisite_ids": []})

    results = logic.search_courses(department="CS")

    assert len(results) == 1
    assert results[0]["department"] == "CS"


def test_search_courses_by_keyword():
    logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                          "department": "CS", "description": "Patterns and design", "credits": 3,
                          "prerequisite_ids": []})

    results = logic.search_courses(keyword="Architecture")
    assert len(results) == 1

    results2 = logic.search_courses(keyword="nonexistent-term")
    assert len(results2) == 0


def test_search_courses_by_instructor_id():
    """instructor_id filters at the ClassListing level, not the Course level."""
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })

    results = logic.search_courses(instructor_id=instructor)
    assert len(results) == 1

    results_none = logic.search_courses(instructor_id=99999)
    assert len(results_none) == 0


# ---------------------------------------------------------------------------
# Class Listings
# ---------------------------------------------------------------------------

def test_create_and_get_class_listing():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})

    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon/Wed 9:00-10:30",
        "room": "301", "capacity": 30
    })

    fetched = logic.get_class_listing(listing["id"])

    assert isinstance(fetched, ClassListing)
    assert fetched.capacity == 30
    assert fetched.enrolled_count == 0
    assert fetched.is_full() is False
    assert fetched.get_seats_available() == 30


def test_get_class_listing_nonexistent_raises_not_found():
    with pytest.raises(NotFoundError):
        logic.get_class_listing(999)


def test_update_class_listing():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })

    updated = logic.update_class_listing(listing["id"], {"capacity": 40, "room": None,
                                                           "schedule": None, "semester": None,
                                                           "instructor_id": None})

    assert updated["capacity"] == 40


def test_delete_class_listing():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })

    logic.delete_class_listing(listing["id"])

    with pytest.raises(NotFoundError):
        logic.get_class_listing(listing["id"])


# ---------------------------------------------------------------------------
# Programs
# ---------------------------------------------------------------------------

def test_create_program_with_required_courses():
    c1 = logic.create_course({"name": "Intro to Programming", "course_number": "CS101",
                               "department": "CS", "description": "", "credits": 3,
                               "prerequisite_ids": []})
    c2 = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                               "department": "CS", "description": "", "credits": 3,
                               "prerequisite_ids": []})

    program = logic.create_program({
        "name": "BSc Computer Science", "total_credits": 6,
        "required_course_ids": [c1["id"], c2["id"]]
    })

    assert program["required_course_ids"] == [c1["id"], c2["id"]]


def test_get_program_required_course_ids():
    """
    This is the exact function notification/observers.py calls to check
    whether a dropped course is required in the student's program.
    """
    c1 = logic.create_course({"name": "Intro to Programming", "course_number": "CS101",
                               "department": "CS", "description": "", "credits": 3,
                               "prerequisite_ids": []})
    program = logic.create_program({
        "name": "BSc Computer Science", "total_credits": 3,
        "required_course_ids": [c1["id"]]
    })

    required_ids = logic.get_program_required_course_ids(program["id"])
    assert required_ids == [c1["id"]]


def test_get_program_nonexistent_raises_not_found():
    with pytest.raises(NotFoundError):
        logic.get_program(999)


def test_update_program_changes_required_courses():
    c1 = logic.create_course({"name": "A", "course_number": "C1",
                               "department": "CS", "description": "", "credits": 3,
                               "prerequisite_ids": []})
    c2 = logic.create_course({"name": "B", "course_number": "C2",
                               "department": "CS", "description": "", "credits": 3,
                               "prerequisite_ids": []})
    program = logic.create_program({
        "name": "BSc Computer Science", "total_credits": 3,
        "required_course_ids": [c1["id"]]
    })

    updated = logic.update_program(program["id"], {
        "required_course_ids": [c1["id"], c2["id"]], "name": None, "total_credits": None
    })

    assert set(updated["required_course_ids"]) == {c1["id"], c2["id"]}


def test_list_programs():
    logic.create_program({"name": "BSc CS", "total_credits": 3, "required_course_ids": []})
    logic.create_program({"name": "BSc Business", "total_credits": 3, "required_course_ids": []})

    programs = logic.list_programs()
    assert len(programs) == 2


# ---------------------------------------------------------------------------
# Course Change Requests (State pattern)
# ---------------------------------------------------------------------------

def test_submit_change_request_starts_pending():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })

    request = logic.submit_change_request(
        instructor, listing["id"], "capacity", "Please increase capacity to 40"
    )

    assert request["status"] == "Pending"
    assert request["created_at"] is not None


def test_approve_change_request_transitions_to_approved():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })
    request = logic.submit_change_request(instructor, listing["id"], "capacity", "Increase capacity")

    approved = logic.approve_change_request(request["id"])

    assert approved["status"] == "Approved"
    assert approved["approved_at"] is not None


def test_approve_already_approved_request_raises_invalid_transition():
    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 30
    })
    request = logic.submit_change_request(instructor, listing["id"], "capacity", "Increase capacity")
    logic.approve_change_request(request["id"])

    with pytest.raises(InvalidStateTransitionError):
        logic.approve_change_request(request["id"])


def test_approve_nonexistent_request_raises_not_found():
    with pytest.raises(NotFoundError):
        logic.approve_change_request(999)


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

def test_capacity_report_filters_by_threshold():
    from modules.course import reporting

    instructor = _create_instructor()
    course = logic.create_course({"name": "Software Architecture", "course_number": "SCS2303",
                                   "department": "CS", "description": "", "credits": 3,
                                   "prerequisite_ids": []})
    listing = logic.create_class_listing({
        "course_id": course["id"], "instructor_id": instructor,
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301", "capacity": 10
    })

    with get_db() as conn:
        conn.execute("UPDATE class_listings SET enrolled_count = 9 WHERE id = ?", (listing["id"],))
        conn.commit()

    report = reporting.capacity_report(threshold=0.5)
    assert len(report) == 1
    assert report[0]["class_listing_id"] == listing["id"]

    report_high = reporting.capacity_report(threshold=0.95)
    assert len(report_high) == 0
    