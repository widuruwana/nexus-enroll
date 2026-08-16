from modules.grading.logic import get_roster as fetch_roster, submit_grade, submit_batch_grades
from modules.course.logic import submit_change_request
from modules.notification.repository import fetch_notifications

def get_roster(class_listing_id):
    return fetch_roster(class_listing_id)

def drop_class(enrolment_id):
    return drop(enrolment_id)

def get_schedule(student_id):
    return get_student_schedule(student_id)

def get_academic_progress(student_id):
    return get_progress(student_id)

def get_notifications(user_id):
    return fetch_notifications(user_id)

def get_course_detail(course_id):
    return get_course(course_id)


def browse_courses(department=None, course_number=None, keyword=None,
                   instructor_id=None, semester=None):
    return search_courses(department, course_number, keyword, instructor_id, semester)