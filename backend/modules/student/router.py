from fastapi import APIRouter, Header
from . import facade

router = APIRouter()


@router.get("/student/courses")
def browse_courses(department: str | None = None, course_number: str | None = None,
                    keyword: str | None = None, instructor_id: int | None = None,
                    semester: str | None = None):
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
def get_schedule(x_user_id: int = Header(...)):
    return facade.get_schedule(x_user_id)


@router.get("/student/progress")
def get_academic_progress(x_user_id: int = Header(...)):
    return facade.get_academic_progress(x_user_id)


@router.get("/student/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)