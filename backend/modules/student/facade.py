"""
student/facade.py

Thin wrapper exposing student-facing operations. Calls directly into
the domain modules — no business logic of its own, per the Facade pattern.
"""

from modules.enrolment.logic import enrol, drop, get_student_schedule, get_enrolment_by_id
from modules.course.logic import search_courses, get_course_detail
from modules.user.logic import get_progress
from modules.notification.repository import fetch_notifications
from shared.exceptions import ForbiddenError


def browse_courses(department=None, course_number=None, keyword=None,
                    instructor_id=None, semester=None):
    return search_courses(department, course_number, keyword, instructor_id, semester)


def get_course_detail_view(course_id):
    return get_course_detail(course_id)


def enrol_student(student_id, class_listing_id):
    return enrol(student_id, class_listing_id)


def drop_class(student_id, enrolment_id):
    """
    Verifies the enrolment belongs to the calling student before dropping.
    Previously this had no ownership check at all — any caller could drop
    any enrolment by id.
    """
    enrolment = get_enrolment_by_id(enrolment_id)
    if enrolment["student_id"] != student_id:
        raise ForbiddenError("You can only drop your own enrolments.")
    return drop(enrolment_id)


def get_schedule(student_id):
    return get_student_schedule(student_id)


def get_academic_progress(student_id):
    return get_progress(student_id)


def get_notifications(user_id):
    return {"user_id": user_id, "notifications": fetch_notifications(user_id)}
