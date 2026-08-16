"""
shared/entities.py

Domain entity classes for NexusEnroll.
These are plain data containers representing the core concepts in the system.
They hold data and simple derived properties only.

Rules:
- No business logic in these classes.
- No database access in these classes.
- No HTTP or API concerns in these classes.
- Mutation (e.g. updating enrolled_count, marking a course completed) is
  handled by the relevant module's logic.py, not here.

All modules import their needed entities from this file.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


# ---------------------------------------------------------------------------
# User hierarchy
# Used by: user module (factory.py, logic.py, repository.py)
# ---------------------------------------------------------------------------

@dataclass
class User:
    """
    Abstract base for all user types.
    Not instantiated directly — use Student, Faculty, or Admin.
    Created via ConcreteUserFactory (Factory Method pattern in user/factory.py).
    """
    id: int
    name: str
    email: str
    is_active: bool = True

    def get_role(self) -> str:
        """
        Overridden by each subclass to return the role string.
        Used by the auth layer to check X-User-Role header.
        """
        raise NotImplementedError("Subclasses must implement get_role()")


@dataclass
class Student(User):
    """
    A student user.
    completed_courses is a list of dicts: [{course_id: int, grade: str}]
    Updated by user/logic.py:mark_course_completed() when a grade is approved.
    """
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None
    completed_courses: list = field(default_factory=list)

    def get_role(self) -> str:
        return "student"

    def has_completed(self, course_id: int) -> bool:
        """
        Returns True if the student has a completed entry for the given course_id.
        Used by PrerequisiteCheck (Strategy pattern) in enrolment/strategies.py.
        """
        return any(c["course_id"] == course_id for c in self.completed_courses)


@dataclass
class Faculty(User):
    """
    A faculty member (instructor).
    Linked to ClassListings via ClassListing.instructor_id.
    """
    department: str = ""

    def get_role(self) -> str:
        return "faculty"

    def get_full_name(self) -> str:
        return self.name


@dataclass
class Admin(User):
    """
    An administrator user.
    Has access to all system management operations via the admin facade.
    """
    def get_role(self) -> str:
        return "admin"

    def get_full_name(self) -> str:
        return self.name


# ---------------------------------------------------------------------------
# Course and ClassListing
# Used by: course module, enrolment module, grading module
# ---------------------------------------------------------------------------

@dataclass
class Course:
    """
    An academic subject in the catalogue.
    e.g. CS301 Software Architecture, 3 credits.

    A Course is a permanent catalogue entry.
    The specific scheduled instance a student attends is a ClassListing.

    prerequisite_ids: list of Course.id values that must be completed
    before a student can enrol in a ClassListing of this course.
    Checked by PrerequisiteCheck (Strategy pattern) in enrolment/strategies.py.
    """
    id: int
    name: str
    course_number: str
    department: str
    description: str
    credits: int
    prerequisite_ids: list = field(default_factory=list)


@dataclass
class ClassListing:
    """
    A specific scheduled instance of a Course for a given semester.
    e.g. CS301, Semester 1 2026, Monday/Wednesday 9am, Room 301, Prof. Silva, 30 seats.

    Students enrol into a ClassListing, not a Course directly.
    Faculty teach a ClassListing and submit grades per ClassListing.
    Capacity and waitlist are tracked at the ClassListing level.

    enrolled_count is updated by enrolment/logic.py inside a transaction.
    It is never mutated directly on this entity.
    """
    id: int
    course_id: int
    instructor_id: int
    semester: str
    schedule: str
    room: str
    capacity: int
    enrolled_count: int = 0

    def get_seats_available(self) -> int:
        """
        Returns the number of seats currently available.
        Used by CapacityCheck (Strategy pattern) in enrolment/strategies.py.
        """
        return self.capacity - self.enrolled_count

    def is_full(self) -> bool:
        """
        Returns True if enrolled_count has reached or exceeded capacity.
        Used by CapacityCheck (Strategy pattern) in enrolment/strategies.py.
        """
        return self.enrolled_count >= self.capacity


# ---------------------------------------------------------------------------
# Program
# Used by: user module (progress tracking), course module (reporting),
#          notification module (advisor alert check)
# ---------------------------------------------------------------------------

@dataclass
class Program:
    """
    A degree programme.
    e.g. BSc Computer Science, 120 credits.

    required_course_ids: the Course.id values a student must complete
    to finish the programme. Used to compute academic progress.
    Remaining courses computed by user/logic.py, not here.
    """
    id: int
    name: str
    total_credits: int
    required_course_ids: list = field(default_factory=list)


# ---------------------------------------------------------------------------
# Enrolment
# Used by: enrolment module, grading module, notification module
# ---------------------------------------------------------------------------

@dataclass
class Enrolment:
    """
    Records a student's participation in a ClassListing.
    Status is one of: enrolled | waitlisted | dropped.

    Waitlist is managed directly on this entity — there is no separate
    WaitlistEntry class. waitlist_position is set when status is waitlisted
    and cleared when the student is promoted to enrolled.

    Drop and waitlist promotion are transactional operations in
    enrolment/logic.py. They are never triggered from this entity directly.
    """
    id: int
    student_id: int
    class_listing_id: int
    status: str                              # "enrolled" | "waitlisted" | "dropped"
    timestamp: datetime = field(default_factory=datetime.now)
    waitlist_position: Optional[int] = None  # only set when status == "waitlisted"

    def is_active(self) -> bool:
        """Returns True if the student is currently enrolled (not waitlisted or dropped)."""
        return self.status == "enrolled"

    def is_waitlisted(self) -> bool:
        """Returns True if the student is on the waitlist for this ClassListing."""
        return self.status == "waitlisted"


# ---------------------------------------------------------------------------
# Grade
# Used by: grading module
# ---------------------------------------------------------------------------

@dataclass
class Grade:
    """
    A grade submitted by faculty for a student's Enrolment in a ClassListing.

    State is one of: Pending | Submitted.
    State transitions are managed by the State pattern in grading/states.py.
    approve() lives on GradeState, not here.

    When state moves to Submitted, grading/logic.py calls
    user/logic.mark_course_completed(student_id, course_id, grade_value)
    to update the student's academic record.

    Valid grade values: A+, A, A-, B+, B, B-, C+, C, C-, D, F
    """
    id: int
    enrolment_id: int
    value: str
    state: str = "Pending"                   # "Pending" | "Submitted"

    VALID_VALUES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]

    def is_submitted(self) -> bool:
        """Returns True if this grade has been approved and submitted."""
        return self.state == "Submitted"

    @staticmethod
    def is_valid_value(value: str) -> bool:
        """
        Checks whether the given grade value is in the allowed set.
        Used by grading/logic.py before creating a Grade.
        """
        return value in Grade.VALID_VALUES