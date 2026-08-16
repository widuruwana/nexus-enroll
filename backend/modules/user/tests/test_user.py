"""
user/tests/test_user.py

Unit tests for the user module.
Each test gets a fresh database via the setup_database fixture.
Uses a real database (not mocked) since the user module has no complex
cross-module dependencies that need stubbing.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../../'))

from shared.database import init_db, get_db, DB_PATH
from shared.exceptions import NotFoundError, ValidationError
from modules.user import logic


@pytest.fixture(autouse=True)
def setup_database():
    init_db()
    yield
    with get_db() as conn:
        conn.execute("DELETE FROM students")
        conn.execute("DELETE FROM faculty")
        conn.execute("DELETE FROM users")
        conn.execute("DELETE FROM programs")
        conn.execute("DELETE FROM courses")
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


def test_create_user_invalid_role_raises():
    """Factory rejects an unknown role before any database write happens."""
    with pytest.raises(ValidationError) as exc_info:
        logic.create_user({
            "name": "Bad Role",
            "email": "bad@test.com",
            "role": "superuser"
        })
    assert exc_info.value.reason == "invalid_role"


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


def test_update_user_changes_advisor_id():
    """
    Regression test: advisor_id was previously accepted by UserUpdate but
    silently dropped in repository.update_user(). This confirms the fix —
    updating advisor_id actually persists.

    advisor_id has a real foreign key constraint (students.advisor_id
    references users.id), so this test creates a real faculty account
    to use as the advisor rather than an arbitrary number.
    """
    advisor = logic.create_user({
        "name": "Prof Silva",
        "email": "silva_advisor@test.com",
        "role": "faculty"
    })

    student = logic.create_user({
        "name": "Alice",
        "email": "alice@test.com",
        "role": "student",
        "program_id": None,
        "advisor_id": None
    })

    logic.update_user(student["id"], {"advisor_id": advisor["id"]})
    result = logic.get_user(student["id"])

    assert result["advisor_id"] == advisor["id"]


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


# ---------------------------------------------------------------------------
# get_progress tests — previously had zero coverage despite being the
# most complex function in the module and the one that had raw SQL
# directly in logic.py before the fix.
# ---------------------------------------------------------------------------

def _seed_program_and_courses():
    """Helper: inserts a program with two required courses directly into the DB."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO courses (id, name, course_number, department, description, credits, prerequisite_ids) "
            "VALUES (101, 'Intro to Programming', 'CS101', 'CS', '', 3, '[]')"
        )
        conn.execute(
            "INSERT INTO courses (id, name, course_number, department, description, credits, prerequisite_ids) "
            "VALUES (201, 'Software Architecture', 'CS201', 'CS', '', 3, '[]')"
        )
        conn.execute(
            "INSERT INTO programs (id, name, total_credits, required_course_ids) "
            "VALUES (1, 'BSc Computer Science', 6, '[101, 201]')"
        )
        conn.commit()


def test_get_progress_no_completed_courses():
    """A student with no completed courses sees all required courses as remaining."""
    _seed_program_and_courses()
    user = logic.create_user({
        "name": "Alice", "email": "alice@test.com",
        "role": "student", "program_id": 1
    })

    progress = logic.get_progress(user["id"])

    assert progress["program_name"] == "BSc Computer Science"
    assert len(progress["completed_courses"]) == 0
    assert len(progress["remaining_courses"]) == 2
    assert progress["total_credits_completed"] == 0
    assert progress["total_credits_required"] == 6


def test_get_progress_with_one_completed_course():
    """Completing one of two required courses moves it out of remaining."""
    _seed_program_and_courses()
    user = logic.create_user({
        "name": "Alice", "email": "alice@test.com",
        "role": "student", "program_id": 1
    })

    logic.mark_course_completed(user["id"], 101, "A")
    progress = logic.get_progress(user["id"])

    assert len(progress["completed_courses"]) == 1
    assert progress["completed_courses"][0]["course_id"] == 101
    assert progress["completed_courses"][0]["grade"] == "A"
    assert len(progress["remaining_courses"]) == 1
    assert progress["remaining_courses"][0]["course_id"] == 201
    assert progress["total_credits_completed"] == 3


def test_get_progress_no_program_raises():
    """A student with no program_id raises a ValidationError, not a crash."""
    user = logic.create_user({
        "name": "Bob", "email": "bob@test.com",
        "role": "student", "program_id": None
    })

    with pytest.raises(ValidationError) as exc_info:
        logic.get_progress(user["id"])
    assert exc_info.value.reason == "no_program"


def test_create_student_with_nonexistent_program_raises_validation_error():
    """
    program_id has a real foreign key constraint (students.program_id
    references programs.id). Creating a student with a program_id that
    doesn't exist is now correctly rejected at creation time with a
    ValidationError, rather than silently succeeding and failing later.
    """
    with pytest.raises(ValidationError) as exc_info:
        logic.create_user({
            "name": "Carol", "email": "carol@test.com",
            "role": "student", "program_id": 999
        })
    assert exc_info.value.reason == "invalid_reference"


def test_get_progress_nonexistent_program_raises_not_found():
    """
    Tests get_progress()'s own NotFoundError guard for a program_id that
    doesn't exist. Since program_id is now foreign-key enforced at creation,
    this scenario is simulated by creating the student without a program
    and then directly setting an orphaned program_id in the database —
    representing data drift rather than a normal creation path.
    """
    user = logic.create_user({
        "name": "Carol", "email": "carol@test.com",
        "role": "student", "program_id": None
    })

    with get_db() as conn:
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.execute(
            "UPDATE students SET program_id = 999 WHERE user_id = ?",
            (user["id"],)
        )
        conn.commit()
        conn.execute("PRAGMA foreign_keys = ON")

    with pytest.raises(NotFoundError):
        logic.get_progress(user["id"])


def test_get_progress_non_student_raises_not_found():
    """Calling get_progress on a faculty or admin account raises NotFoundError."""
    faculty = logic.create_user({
        "name": "Prof Silva", "email": "silva@test.com", "role": "faculty"
    })

    with pytest.raises(NotFoundError):
        logic.get_progress(faculty["id"])