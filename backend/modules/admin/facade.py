from modules.user.logic import (
    create_user as save_user,
    update_user as modify_user,
    deactivate_user as remove_user
)
from modules.course.logic import (
    create_course as save_course,
    update_course as modify_course,
    delete_course as remove_course,
    create_class_listing as save_class_listing,
    update_class_listing as modify_class_listing,
    delete_class_listing as remove_class_listing,
    create_program as save_program,
    update_program as modify_program,
    approve_change_request as confirm_change_request
)
from modules.enrolment.logic import enrol_override as force_enrol
from modules.grading.logic import approve_grade as confirm_grade
from modules.course.reporting import (
    enrolment_report as fetch_enrolment_report,
    workload_report as fetch_workload_report,
    popularity_report as fetch_popularity_report,
    capacity_report as fetch_capacity_report
)
from modules.notification.repository import fetch_notifications


def create_user(user_data):
    return save_user(user_data)

def update_user(user_id, user_data):
    return modify_user(user_id, user_data)

def deactivate_user(user_id):
    return remove_user(user_id)

def create_course(course_data):
    return save_course(course_data)

def update_course(course_id, course_data):
    return modify_course(course_id, course_data)

def delete_course(course_id):
    return remove_course(course_id)

def create_class_listing(class_data):
    return save_class_listing(class_data)

def update_class_listing(class_listing_id, class_data):
    return modify_class_listing(class_listing_id, class_data)

def delete_class_listing(class_listing_id):
    return remove_class_listing(class_listing_id)

def create_program(program_data):
    return save_program(program_data)

def update_program(program_id, program_data):
    return modify_program(program_id, program_data)

def enrol_override(student_id, class_listing_id):
    return force_enrol(student_id, class_listing_id)

def approve_grade(grade_id):
    return confirm_grade(grade_id)

def approve_change_request(request_id):
    return confirm_change_request(request_id)

def enrolment_report(filters=None):
    return fetch_enrolment_report(filters)

def workload_report(filters=None):
    return fetch_workload_report(filters)

def popularity_report(filters=None):
    return fetch_popularity_report(filters)

def capacity_report(filters=None):
    return fetch_capacity_report(filters)

def get_notifications(user_id):
    return fetch_notifications(user_id)