"""
backend/modules/enrolment/strategies.py

Strategy pattern for enrolment validation.
Each validation rule is a separate class implementing ValidationStrategy.
EnrolmentLogic composes a list of these and runs them in order.

Adding a new rule = add a new class here and append it to the validators list
in logic.py. No changes to existing code needed (satisfies OCP).

The admin override endpoint skips all strategies entirely.
"""

from abc import ABC, abstractmethod
from shared.entities import ClassListing, Course, Student


class ValidationStrategy(ABC):
    """
    Abstract base class for all enrolment validation rules.
    Each concrete strategy implements validate() and returns
    a tuple of (passed: bool, reason: str).

    reason is an empty string when passed is True.
    reason is a short machine-readable string when passed is False,
    matching the 'reason' field in the API error response.
    """

    @abstractmethod
    def validate(self, student_id: int, class_listing_id: int) -> tuple[bool, str]:
        pass


class PrerequisiteCheck(ValidationStrategy):
    """
    Checks that the student has completed all prerequisites for the course
    associated with the given ClassListing.

    Returns (False, "missing_prerequisites") if any prerequisite is missing.
    Returns (True, "") if all prerequisites are satisfied or the course has none.

    Design note: this strategy calls into the course and user modules to fetch
    the required data. It does not access the database directly.
    """

    def validate(self, student_id: int, class_listing_id: int) -> tuple[bool, str]:
        # Import here to avoid circular imports at module load time
        from modules.course.logic import get_class_listing, get_course
        from modules.user.logic import get_student

        class_listing = get_class_listing(class_listing_id)
        course = get_course(class_listing.course_id)
        student = get_student(student_id)

        for prereq_id in course.prerequisite_ids:
            if not student.has_completed(prereq_id):
                return False, "missing_prerequisites"

        return True, ""


class CapacityCheck(ValidationStrategy):
    """
    Checks the current capacity of the ClassListing.

    This strategy always returns (True, "") because a full class does not
    result in rejection — it results in waitlisting. The actual full/not-full
    decision is handled in logic.py after all strategies have passed.

    The strategy exists as a named class so it is explicitly documented
    as part of the validation chain and can be extended later if needed
    (e.g. to block enrolment entirely above a hard cap).
    """

    def validate(self, student_id: int, class_listing_id: int) -> tuple[bool, str]:
        return True, ""


class TimeConflictCheck(ValidationStrategy):
    """
    Checks whether the requested ClassListing's schedule conflicts with any
    ClassListing the student is already actively enrolled in.

    Schedule format is a plain string (e.g. "Mon/Wed 9:00-10:30").
    Conflict detection compares schedule strings directly — if any active
    enrolment shares the same schedule string as the new ClassListing,
    it is considered a conflict.

    Note: this is a simplified schedule conflict check suitable for a
    proof-of-concept. A production system would parse day/time ranges properly.

    Returns (False, "time_conflict") if a conflict is found.
    Returns (True, "") if no conflicts exist.
    """

    def validate(self, student_id: int, class_listing_id: int) -> tuple[bool, str]:
        from modules.course.logic import get_class_listing
        from modules.enrolment.repository import get_enrolments_for_student

        new_listing = get_class_listing(class_listing_id)
        active_enrolments = get_enrolments_for_student(student_id)

        for enrolment in active_enrolments:
            if enrolment["status"] != "enrolled":
                continue
            if enrolment["class_listing_id"] == class_listing_id:
                continue

            existing_listing = get_class_listing(enrolment["class_listing_id"])
            if existing_listing.schedule == new_listing.schedule:
                return False, "time_conflict"

        return True, ""