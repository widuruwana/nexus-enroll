"""
backend/modules/enrolment/tests/test_enrolment.py

Unit tests for the enrolment module.
Strategy tests stub cross-module calls.
Logic tests mock the database connection so they do not affect the real database.
Cross-module dependencies are stubbed.

Run with:
    pytest backend/modules/enrolment/tests/test_enrolment.py -v
"""

import pytest
from unittest.mock import patch, MagicMock
from shared.entities import Student, ClassListing, Course, Enrolment
from shared.exceptions import ValidationError, ConflictError, NotFoundError
from shared.events import clear_all


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def clear_event_bus():
    """Reset the event bus before each test so handlers don't bleed across tests."""
    clear_all()
    yield
    clear_all()


def make_student(completed_courses=None):
    return Student(
        id=1, name="Alice", email="alice@uni.ac",
        program_id=1, advisor_id=None,
        completed_courses=completed_courses or []
    )


def make_class_listing(capacity=30, enrolled_count=0, schedule="Mon/Wed 9:00-10:30"):
    return ClassListing(
        id=1, course_id=1, instructor_id=1,
        semester="S1 2026", schedule=schedule,
        room="301", capacity=capacity, enrolled_count=enrolled_count
    )


def make_course(prerequisite_ids=None):
    return Course(
        id=1, name="Software Architecture", course_number="SCS2303",
        department="CS", description="", credits=3,
        prerequisite_ids=prerequisite_ids or []
    )


# ---------------------------------------------------------------------------
# Strategy tests
# ---------------------------------------------------------------------------

class TestPrerequisiteCheck:

    def test_passes_when_no_prerequisites(self):
        from modules.enrolment.strategies import PrerequisiteCheck
        with patch("modules.course.logic.get_class_listing", return_value=make_class_listing(), create=True), \
             patch("modules.course.logic.get_course", return_value=make_course(prerequisite_ids=[]), create=True), \
             patch("modules.user.logic.get_student", return_value=make_student(), create=True):
            passed, reason = PrerequisiteCheck().validate(1, 1)
            assert passed is True

    def test_passes_when_prerequisites_completed(self):
        from modules.enrolment.strategies import PrerequisiteCheck
        student = make_student(completed_courses=[{"course_id": 2, "grade": "A"}])
        course = make_course(prerequisite_ids=[2])
        with patch("modules.course.logic.get_class_listing", return_value=make_class_listing(), create=True), \
             patch("modules.course.logic.get_course", return_value=course, create=True), \
             patch("modules.user.logic.get_student", return_value=student, create=True):
            passed, reason = PrerequisiteCheck().validate(1, 1)
            assert passed is True

    def test_fails_when_prerequisite_missing(self):
        from modules.enrolment.strategies import PrerequisiteCheck
        student = make_student(completed_courses=[])
        course = make_course(prerequisite_ids=[99])
        with patch("modules.course.logic.get_class_listing", return_value=make_class_listing(), create=True), \
             patch("modules.course.logic.get_course", return_value=course, create=True), \
             patch("modules.user.logic.get_student", return_value=student, create=True):
            passed, reason = PrerequisiteCheck().validate(1, 1)
            assert passed is False
            assert reason == "missing_prerequisites"


class TestCapacityCheck:

    def test_always_passes(self):
        from modules.enrolment.strategies import CapacityCheck
        passed, reason = CapacityCheck().validate(1, 1)
        assert passed is True
        assert reason == ""


class TestTimeConflictCheck:

    def test_passes_when_no_existing_enrolments(self):
        from modules.enrolment.strategies import TimeConflictCheck
        with patch("modules.enrolment.repository.get_enrolments_for_student", return_value=[]), \
             patch("modules.course.logic.get_class_listing", return_value=make_class_listing(), create=True):
            passed, reason = TimeConflictCheck().validate(1, 1)
            assert passed is True

    def test_fails_when_schedule_conflict(self):
        from modules.enrolment.strategies import TimeConflictCheck
        existing_enrolment = {"class_listing_id": 2, "status": "enrolled"}
        conflicting_listing = make_class_listing(schedule="Mon/Wed 9:00-10:30")
        conflicting_listing.id = 2
        new_listing = make_class_listing(schedule="Mon/Wed 9:00-10:30")

        def mock_get_class_listing(id):
            if id == 1:
                return new_listing
            return conflicting_listing

        with patch("modules.enrolment.repository.get_enrolments_for_student",
                   return_value=[existing_enrolment]), \
             patch("modules.course.logic.get_class_listing", side_effect=mock_get_class_listing, create=True):
            passed, reason = TimeConflictCheck().validate(1, 1)
            assert passed is False
            assert reason == "time_conflict"

    def test_passes_when_no_schedule_conflict(self):
        from modules.enrolment.strategies import TimeConflictCheck
        existing_enrolment = {"class_listing_id": 2, "status": "enrolled"}
        existing_listing = make_class_listing(schedule="Tue/Thu 2:00-3:30")
        existing_listing.id = 2
        new_listing = make_class_listing(schedule="Mon/Wed 9:00-10:30")

        def mock_get_class_listing(id):
            if id == 1:
                return new_listing
            return existing_listing

        with patch("modules.enrolment.repository.get_enrolments_for_student",
                   return_value=[existing_enrolment]), \
             patch("modules.course.logic.get_class_listing", side_effect=mock_get_class_listing, create=True):
            passed, reason = TimeConflictCheck().validate(1, 1)
            assert passed is True


# ---------------------------------------------------------------------------
# Logic tests
# ---------------------------------------------------------------------------

class TestEnrolLogic:

    def test_enrol_success(self):
        from modules.enrolment import logic
        mock_listing = make_class_listing(capacity=30, enrolled_count=0)
        mock_enrolment = {
            "id": 1, "student_id": 1, "class_listing_id": 1,
            "status": "enrolled", "waitlist_position": None, "timestamp": "2026-08-16T09:00:00"
        }
        with patch("modules.enrolment.repository.get_enrolment_for_student_and_listing", return_value=None), \
             patch("modules.enrolment.strategies.PrerequisiteCheck.validate", return_value=(True, "")), \
             patch("modules.enrolment.strategies.TimeConflictCheck.validate", return_value=(True, "")), \
             patch("modules.enrolment.strategies.CapacityCheck.validate", return_value=(True, "")), \
             patch("modules.course.logic.get_class_listing", return_value=mock_listing, create=True), \
             patch("modules.enrolment.repository.get_enrolment", return_value=mock_enrolment), \
             patch("shared.events.publish"):
            with patch("modules.enrolment.logic.get_db") as mock_db:
                mock_conn = MagicMock()
                mock_conn.__enter__ = MagicMock(return_value=mock_conn)
                mock_conn.__exit__ = MagicMock(return_value=False)
                mock_conn.execute.return_value.lastrowid = 1
                mock_db.return_value = mock_conn
                result = logic.enrol(1, 1)
                assert result["status"] == "enrolled"

    def test_enrol_conflict_raises(self):
        from modules.enrolment import logic
        with patch("modules.enrolment.repository.get_enrolment_for_student_and_listing",
                   return_value={"id": 1, "status": "enrolled"}):
            with pytest.raises(ConflictError):
                logic.enrol(1, 1)

    def test_enrol_prereq_failure_raises(self):
        from modules.enrolment import logic
        with patch("modules.enrolment.repository.get_enrolment_for_student_and_listing", return_value=None), \
             patch("modules.enrolment.strategies.PrerequisiteCheck.validate",
                   return_value=(False, "missing_prerequisites")):
            with pytest.raises(ValidationError) as exc_info:
                logic.enrol(1, 1)
            assert exc_info.value.reason == "missing_prerequisites"

    def test_enrol_full_class_waitlists(self):
        from modules.enrolment import logic
        mock_listing = make_class_listing(capacity=1, enrolled_count=1)
        mock_enrolment = {
            "id": 2, "student_id": 1, "class_listing_id": 1,
            "status": "waitlisted", "waitlist_position": 1, "timestamp": "2026-08-16T09:00:00"
        }
        with patch("modules.enrolment.repository.get_enrolment_for_student_and_listing", return_value=None), \
             patch("modules.enrolment.strategies.PrerequisiteCheck.validate", return_value=(True, "")), \
             patch("modules.enrolment.strategies.TimeConflictCheck.validate", return_value=(True, "")), \
             patch("modules.enrolment.strategies.CapacityCheck.validate", return_value=(True, "")), \
             patch("modules.course.logic.get_class_listing", return_value=mock_listing, create=True), \
             patch("modules.enrolment.repository.get_max_waitlist_position", return_value=0), \
             patch("modules.enrolment.repository.create_enrolment", return_value=mock_enrolment), \
             patch("shared.events.publish"):
            result = logic.enrol(1, 1)
            assert result["status"] == "waitlisted"
            assert result["waitlist_position"] == 1

    def test_drop_not_found_raises(self):
        from modules.enrolment import logic
        with patch("modules.enrolment.repository.get_enrolment", return_value=None):
            with pytest.raises(NotFoundError):
                logic.drop(999)

    def test_drop_already_dropped_raises(self):
        from modules.enrolment import logic
        with patch("modules.enrolment.repository.get_enrolment",
                   return_value={"id": 1, "status": "dropped", "class_listing_id": 1, "student_id": 1}):
            with pytest.raises(ValidationError) as exc_info:
                logic.drop(1)
            assert exc_info.value.reason == "already_dropped"

    def test_override_skips_validation(self):
        from modules.enrolment import logic
        mock_enrolment = {
            "id": 1, "student_id": 1, "class_listing_id": 1,
            "status": "enrolled", "waitlist_position": None, "timestamp": "2026-08-16T09:00:00"
        }
        with patch("modules.enrolment.repository.get_enrolment", return_value=mock_enrolment), \
             patch("modules.enrolment.repository.increment_enrolled_count"):
            with patch("modules.enrolment.logic.get_db") as mock_db:
                mock_conn = MagicMock()
                mock_conn.__enter__ = MagicMock(return_value=mock_conn)
                mock_conn.__exit__ = MagicMock(return_value=False)
                mock_conn.execute.return_value.lastrowid = 1
                mock_db.return_value = mock_conn
                result = logic.enrol_override(1, 1, admin_id=99)
                assert result["status"] == "enrolled"
                assert result["override"] is True