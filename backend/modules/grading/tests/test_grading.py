"""
backend/modules/grading/tests/test_grading.py

Unit tests for the grading module.
Cross-module dependencies (course, user) are stubbed with unittest.mock.
Run with:
    pytest backend/modules/grading/tests/test_grading.py -v
"""

import pytest
from unittest.mock import patch
from shared.exceptions import ValidationError, ConflictError, NotFoundError, InvalidStateTransitionError
from shared.entities import ClassListing, Course


def make_class_listing():
    return ClassListing(
        id=1, course_id=1, instructor_id=1,
        semester="S1 2026", schedule="Mon/Wed 9:00-10:30",
        room="301", capacity=30, enrolled_count=12
    )


def make_course():
    return Course(
        id=1, name="Software Architecture", course_number="SCS2303",
        department="CS", description="", credits=3, prerequisite_ids=[]
    )


class TestSubmitGrade:

    def test_submit_valid_grade_creates_pending(self):
        from modules.grading import logic
        mock_grade = {"id": 1, "enrolment_id": 5, "value": "A", "state": "Pending",
                      "submitted_at": "2026-08-16T09:00:00", "approved_at": None}
        with patch("modules.grading.logic.fetch_grade_by_enrolment", return_value=None), \
             patch("modules.grading.logic.insert_grade", return_value=mock_grade):
            result = logic.submit_grade(5, "A")
            assert result["state"] == "Pending"
            assert result["value"] == "A"

    def test_submit_invalid_grade_value_raises(self):
        from modules.grading import logic
        with pytest.raises(ValidationError) as exc_info:
            logic.submit_grade(5, "Z")
        assert exc_info.value.reason == "invalid_grade_value"

    def test_submit_duplicate_grade_raises_conflict(self):
        from modules.grading import logic
        existing = {"id": 1, "enrolment_id": 5, "value": "B", "state": "Pending"}
        with patch("modules.grading.logic.fetch_grade_by_enrolment", return_value=existing):
            with pytest.raises(ConflictError):
                logic.submit_grade(5, "A")


class TestApproveGrade:

    def test_approve_pending_grade_transitions_to_submitted(self):
        from modules.grading import logic
        pending_grade = {"id": 1, "enrolment_id": 5, "value": "A", "state": "Pending"}
        submitted_grade = {"id": 1, "enrolment_id": 5, "value": "A", "state": "Submitted",
                           "approved_at": "2026-08-16T10:00:00"}
        enrolment = {"id": 5, "student_id": 10, "class_listing_id": 1, "status": "enrolled"}

        with patch("modules.grading.logic.fetch_grade", side_effect=[pending_grade, submitted_grade]), \
             patch("modules.grading.logic.update_grade_state"), \
             patch("modules.grading.logic.fetch_enrolment", return_value=enrolment), \
             patch("modules.grading.logic.get_class_listing", return_value=make_class_listing()), \
             patch("modules.grading.logic.mark_course_completed") as mock_mark, \
             patch("modules.grading.logic.publish") as mock_publish:
            result = logic.approve_grade(1)
            assert result["state"] == "Submitted"
            # Verify mark_course_completed was called with the CORRECT student_id and course_id,
            # not the enrolment_id (this was the critical bug in the original code)
            mock_mark.assert_called_once_with(
                student_id=10, course_id=1, grade_value="A"
            )
            mock_publish.assert_called_once()

    def test_approve_already_submitted_raises_invalid_transition(self):
        from modules.grading import logic
        submitted_grade = {"id": 1, "enrolment_id": 5, "value": "A", "state": "Submitted"}
        with patch("modules.grading.logic.fetch_grade", return_value=submitted_grade):
            with pytest.raises(InvalidStateTransitionError):
                logic.approve_grade(1)

    def test_approve_nonexistent_grade_raises_not_found(self):
        from modules.grading import logic
        with patch("modules.grading.logic.fetch_grade", return_value=None):
            with pytest.raises(NotFoundError):
                logic.approve_grade(999)


class TestBatchGrades:

    def test_batch_saves_valid_and_reports_invalid(self):
        from modules.grading import logic

        class FakeGradeItem:
            def __init__(self, enrolment_id, value):
                self.enrolment_id = enrolment_id
                self.value = value

        grades = [
            FakeGradeItem(1, "A"),
            FakeGradeItem(2, "INVALID"),
            FakeGradeItem(3, "B+"),
        ]

        def fake_submit(enrolment_id, value):
            if value == "INVALID":
                raise ValidationError("invalid_grade_value", "Invalid grade value: INVALID")
            return {"id": enrolment_id, "enrolment_id": enrolment_id, "value": value, "state": "Pending"}

        with patch("modules.grading.logic.submit_grade", side_effect=fake_submit):
            result = logic.submit_batch_grades(1, grades)
            assert len(result["saved"]) == 2
            assert len(result["errors"]) == 1
            assert result["errors"][0]["enrolment_id"] == 2

    def test_batch_does_not_roll_back_valid_entries(self):
        from modules.grading import logic

        class FakeGradeItem:
            def __init__(self, enrolment_id, value):
                self.enrolment_id = enrolment_id
                self.value = value

        grades = [FakeGradeItem(1, "A"), FakeGradeItem(2, "BAD")]

        def fake_submit(enrolment_id, value):
            if value == "BAD":
                raise ValidationError("invalid_grade_value", "bad")
            return {"id": enrolment_id, "enrolment_id": enrolment_id, "value": value, "state": "Pending"}

        with patch("modules.grading.logic.submit_grade", side_effect=fake_submit):
            result = logic.submit_batch_grades(1, grades)
            # The valid grade must still be saved even though the second failed
            assert result["saved"][0]["enrolment_id"] == 1


class TestGetRoster:

    def test_get_roster_returns_course_and_students(self):
        from modules.grading import logic
        students = [
            {"enrolment_id": 1, "student_id": 10, "name": "Alice", "email": "alice@uni.ac",
             "grade": "A", "grade_state": "Submitted"},
            {"enrolment_id": 2, "student_id": 11, "name": "Bob", "email": "bob@uni.ac",
             "grade": None, "grade_state": None},
        ]
        with patch("modules.grading.logic.get_class_listing", return_value=make_class_listing()), \
             patch("modules.course.logic.get_course", return_value=make_course(), create=True), \
             patch("modules.grading.logic.fetch_enrolments_for_class_listing", return_value=students):
            result = logic.get_roster(1)
            assert result["class_listing_id"] == 1
            assert result["course_name"] == "Software Architecture"
            assert len(result["students"]) == 2
            