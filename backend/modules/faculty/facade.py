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

def submit_batch_grades(class_listing_id, grades ):
    return save_batch_grades(class_listing_id, grades)

def submit_change_request(course_id, changes):
    return save_change_request(course_id, changes)

def get_notifications(user_id):
    return fetch_notifications(user_id)