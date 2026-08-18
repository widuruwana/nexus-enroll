"""
faculty/facade.py

Thin wrapper exposing faculty-facing operations. Calls directly into
the domain modules — no business logic of its own, per the Facade pattern.
"""

from modules.grading.logic import (
    get_roster as fetch_roster,
    submit_grade as save_grade,
    submit_batch_grades as save_batch_grades
)
from modules.course.logic import submit_change_request as save_change_request
from modules.notification.repository import fetch_notifications


def get_roster(class_listing_id):
    return fetch_roster(class_listing_id)


def submit_grade(enrolment_id, value):
    return save_grade(enrolment_id, value)


def submit_batch_grades(class_listing_id, grades):
    return save_batch_grades(class_listing_id, grades)


def submit_change_request(faculty_id, class_listing_id, change_type, details):
    return save_change_request(faculty_id, class_listing_id, change_type, details)


def get_notifications(user_id):
    return {"user_id": user_id, "notifications": fetch_notifications(user_id)}
