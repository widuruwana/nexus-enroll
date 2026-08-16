"""
user/tests/test_user.py

Unit tests for the user module.
Each test gets a fresh database via the setup_database fixture.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from shared.database import init_db, get_db, DB_PATH
from modules.user import logic


@pytest.fixture(autouse=True)
def setup_database():
    init_db()
    yield
    with get_db() as conn:
        conn.execute("DELETE FROM students")
        conn.execute("DELETE FROM faculty")
        conn.execute("DELETE FROM users")
        conn.commit()

def test_create_student():
    """Factory creates a student account with correct fields."""
    result = logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    assert result["name"] == "Dilshan"
    assert result["email"] == "dilshan@test.com"
    assert result["role"] == "student"
    assert result["is_active"] == 1

def test_create_faculty():
    """Factory creates a faculty account with correct role."""
    result = logic.create_user({
        "name": "Prof Silva",
        "email": "silva@test.com",
        "role": "faculty"
    })

    assert result["name"] == "Prof Silva"
    assert result["role"] == "faculty"
    assert result["is_active"] == 1


def test_create_admin():
    """Factory creates an admin account with correct role."""
    result = logic.create_user({
        "name": "Admin User",
        "email": "admin@test.com",
        "role": "admin"
    })

    assert result["role"] == "admin"
    assert result["is_active"] == 1

def test_factory_creates_correct_subtype():
    """Factory returns Student entity with has_completed method."""
    from modules.user.factory import ConcreteUserFactory
    from shared.entities import Student, Faculty, Admin

    factory = ConcreteUserFactory()

    student = factory.create_user({
        "id": 1, "name": "Test", "email": "t@test.com",
        "role": "student"
    })
    assert isinstance(student, Student)

    faculty = factory.create_user({
        "id": 2, "name": "Test", "email": "t2@test.com",
        "role": "faculty"
    })
    assert isinstance(faculty, Faculty)

    admin = factory.create_user({
        "id": 3, "name": "Test", "email": "t3@test.com",
        "role": "admin"
    })
    assert isinstance(admin, Admin)

def test_login_valid_email():
    """Login with a valid email returns the user."""
    logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    result = logic.login("dilshan@test.com")

    assert result["email"] == "dilshan@test.com"
    assert result["name"] == "Dilshan"


def test_login_unknown_email():
    """Login with unknown email raises NotFoundError."""
    from shared.exceptions import NotFoundError

    with pytest.raises(NotFoundError):
        logic.login("nobody@test.com")

def test_deactivate_sets_is_active_false():
    """Deactivating a user sets is_active to 0."""
    user = logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    logic.deactivate_user(user["id"])
    result = logic.get_user(user["id"])

    assert result["is_active"] == 0


def test_mark_course_completed_appends():
    """mark_course_completed adds a new course to the list."""
    user = logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    logic.mark_course_completed(user["id"], 101, "A")

    from modules.user import repository
    courses = repository.fetch_completed_courses(user["id"])

    assert len(courses) == 1
    assert courses[0]["course_id"] == 101
    assert courses[0]["grade"] == "A"

def test_mark_course_completed_updates_existing_grade():
    """mark_course_completed updates grade if course already in list."""
    user = logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    logic.mark_course_completed(user["id"], 101, "B")
    logic.mark_course_completed(user["id"], 101, "A")

    from modules.user import repository
    courses = repository.fetch_completed_courses(user["id"])

    assert len(courses) == 1
    assert courses[0]["grade"] == "A"


def test_get_student_returns_student_entity():
    """get_student returns a Student entity not a dict."""
    from shared.entities import Student

    user = logic.create_user({
        "name": "Dilshan",
        "email": "dilshan@test.com",
        "role": "student",
        "program_id": None
    })

    student = logic.get_student(user["id"])

    assert isinstance(student, Student)
    assert student.name == "Dilshan"