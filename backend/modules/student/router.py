from fastapi import APIRouter
from . import facade

router = APIRouter()


@router.get("/student/courses")
def browse_courses(department: str = None, course_number: str = None, keyword: str = None,
                    instructor_id: int = None, semester: str = None):
    return facade.browse_courses(department, course_number, keyword, instructor_id, semester)


@router.get("/student/courses/{course_id}")
def get_course_detail(course_id: int):
    return facade.get_course_detail(course_id)


@router.post("/student/enrolments")
def enrol_student(data: dict):
    return facade.enrol_student(data["studentId"], data["classListingId"])


@router.delete("/student/enrolments/{enrolment_id}")
def drop_class(enrolment_id: int):
    return facade.drop_class(enrolment_id)


@router.get("/student/schedule")
def get_schedule(student_id: int):
    return facade.get_schedule(student_id)


@router.get("/student/progress")
def get_academic_progress(student_id: int):
    return facade.get_academic_progress(student_id)


@router.get("/student/notifications")
def get_notifications(user_id: int):
    return facade.get_notifications(user_id)