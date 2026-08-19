"""
admin/facade.py

Thin wrapper exposing admin-facing operations. Calls directly into the
domain modules — no business logic of its own, per the Facade pattern.
"""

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
    approve_change_request as confirm_change_request,
    get_pending_change_requests as fetch_pending_change_requests,
    reject_change_request as deny_change_request
)
from modules.enrolment.logic import enrol_override as force_enrol
from modules.grading.logic import (
    approve_grade as confirm_grade,
    get_pending_grades as fetch_pending_grades
)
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


def enrol_override(student_id, class_listing_id, admin_id):
    """
    Fixed: previously took only (student_id, class_listing_id) and called
    a real function that requires a third parameter, admin_id. Every call
    raised TypeError. admin_id is now required and forwarded through.
    """
    return force_enrol(student_id, class_listing_id, admin_id)


def approve_grade(grade_id):
    return confirm_grade(grade_id)


def get_pending_grades():
    return fetch_pending_grades()


def get_pending_change_requests():
    return fetch_pending_change_requests()


def approve_change_request(request_id):
    return confirm_change_request(request_id)


def reject_change_request(request_id):
    return deny_change_request(request_id)


def enrolment_report(department=None, semester=None):
    """
    Fixed: previously took a single `filters` dict and passed it
    positionally into a function expecting two separate string
    parameters. Since a non-empty dict is always truthy, this always
    attempted to bind a dict as a SQL parameter and crashed on every call.
    """
    return fetch_enrolment_report(department, semester)


def workload_report(semester=None):
    """Fixed: same class of bug as enrolment_report above."""
    return fetch_workload_report(semester)


def popularity_report():
    """
    Fixed: the real function takes zero arguments. The previous version
    always passed one (a filters dict), raising TypeError on every call.
    """
    return fetch_popularity_report()


def capacity_report(threshold, department=None):
    """
    Fixed: the real function requires threshold as its first argument.
    The previous version passed a filters dict into that slot. threshold
    is now a required parameter here too, forwarded from the router,
    which now collects it from the request instead of never asking for
    it at all.
    """
    return fetch_capacity_report(threshold, department)


def get_notifications(user_id):
    return {"user_id": user_id, "notifications": fetch_notifications(user_id)}