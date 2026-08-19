"""
backend/modules/grading/logic.py

Business logic for the grading module.
Handles grade submission, batch submission, approval, and roster retrieval.
Uses the State pattern (states.py) for the Pending -> Submitted transition.
No SQL here — all data access goes through repository.py.
"""

from datetime import datetime

from modules.grading.repository import (
    insert_grade,
    fetch_grade,
    fetch_grade_by_enrolment,
    fetch_enrolment,
    update_grade_state,
    fetch_enrolments_for_class_listing,
    fetch_pending_grades,
)
from modules.grading.states import PendingState, SubmittedState
from shared.exceptions import ValidationError, ConflictError, NotFoundError
from shared.events import publish

from modules.user.logic import mark_course_completed
from modules.course.logic import get_class_listing

VALID_GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]


def submit_grade(enrolment_id: int, value: str) -> dict:
    """
    Submits a single grade for an enrolment.
    Grade starts in the Pending state.
    Raises ValidationError if the grade value is not one of VALID_GRADES.
    Raises ConflictError if a grade already exists for this enrolment.
    """
    if value not in VALID_GRADES:
        raise ValidationError(
            "invalid_grade_value",
            f"Invalid grade value: {value}. Valid values are: {', '.join(VALID_GRADES)}"
        )

    existing_grade = fetch_grade_by_enrolment(enrolment_id)
    if existing_grade:
        raise ConflictError("A grade already exists for this enrolment.")

    return insert_grade(enrolment_id, value)


def approve_grade(grade_id: int) -> dict:
    """
    Approves a grade, transitioning it from Pending to Submitted via the
    State pattern. Raises InvalidStateTransitionError if the grade is
    already Submitted (handled inside SubmittedState.approve()).

    After a successful transition:
    1. Resolves the enrolment to get student_id
    2. Resolves the ClassListing to get course_id
    3. Calls user.logic.mark_course_completed() to update the student's
       academic record (Flow 1 from the project plan)
    4. Publishes grade.approved event
    """
    grade = fetch_grade(grade_id)
    if not grade:
        raise NotFoundError("Grade", grade_id)

    # State pattern: instantiate the correct state and delegate the transition
    state_obj = PendingState() if grade["state"] == "Pending" else SubmittedState()
    state_obj.approve(grade)  # mutates grade["state"] in place, or raises

    approved_at = datetime.now().isoformat()
    update_grade_state(grade_id, grade["state"], approved_at)

    # Resolve the actual student_id and course_id — this was previously
    # using enrolment_id as a stand-in for student_id and a hardcoded
    # course_id, which would have corrupted academic records.
    enrolment = fetch_enrolment(grade["enrolment_id"])
    if not enrolment:
        raise NotFoundError("Enrolment", grade["enrolment_id"])

    class_listing = get_class_listing(enrolment["class_listing_id"])

    mark_course_completed(
        student_id=enrolment["student_id"],
        course_id=class_listing.course_id,
        grade_value=grade["value"]
    )

    publish("grade.approved", {
        "grade_id": grade_id,
        "enrolment_id": grade["enrolment_id"],
        "student_id": enrolment["student_id"],
        "course_id": class_listing.course_id,
        "grade_value": grade["value"]
    })

    return fetch_grade(grade_id)


def get_pending_grades() -> list:
    return fetch_pending_grades()


def submit_batch_grades(class_listing_id: int, grades_list: list) -> dict:
    """
    Submits multiple grades for a ClassListing in one call.
    Invalid entries are skipped and reported in the errors list.
    Valid entries are still saved — no rollback on partial failure.
    """
    result = {"saved": [], "errors": []}
    for g in grades_list:
        try:
            saved_grade = submit_grade(g.enrolment_id, g.value)
            result["saved"].append(saved_grade)
        except (ValidationError, ConflictError) as e:
            reason = e.message if hasattr(e, "message") else str(e)
            result["errors"].append({
                "enrolment_id": g.enrolment_id,
                "value": g.value,
                "reason": reason
            })
    return result


def get_roster(class_listing_id: int) -> dict:
    """
    Returns the class roster for a ClassListing: enrolled students,
    their grade (if any), and grade state (if any).

    ClassListing only stores course_id, not the course's name or number,
    so Course is fetched separately here.
    """
    from modules.course.logic import get_course

    listing = get_class_listing(class_listing_id)
    course = get_course(listing.course_id)
    students = fetch_enrolments_for_class_listing(class_listing_id)

    return {
        "class_listing_id": class_listing_id,
        "course_name": course.name,
        "course_number": course.course_number,
        "semester": listing.semester,
        "students": students
    }
