from fastapi import APIRouter, Header
from . import facade

router = APIRouter()


@router.post("/admin/users")
def create_user(data: dict):
    return facade.create_user(data)


@router.put("/admin/users/{user_id}")
def update_user(user_id: int, data: dict):
    return facade.update_user(user_id, data)


@router.delete("/admin/users/{user_id}")
def deactivate_user(user_id: int):
    return facade.deactivate_user(user_id)


@router.post("/admin/courses")
def create_course(data: dict):
    return facade.create_course(data)


@router.put("/admin/courses/{course_id}")
def update_course(course_id: int, data: dict):
    return facade.update_course(course_id, data)


@router.delete("/admin/courses/{course_id}")
def delete_course(course_id: int):
    return facade.delete_course(course_id)


@router.post("/admin/class-listings")
def create_class_listing(data: dict):
    return facade.create_class_listing(data)


@router.put("/admin/class-listings/{class_listing_id}")
def update_class_listing(class_listing_id: int, data: dict):
    return facade.update_class_listing(class_listing_id, data)


@router.delete("/admin/class-listings/{class_listing_id}")
def delete_class_listing(class_listing_id: int):
    return facade.delete_class_listing(class_listing_id)


@router.post("/admin/programs")
def create_program(data: dict):
    return facade.create_program(data)


@router.put("/admin/programs/{program_id}")
def update_program(program_id: int, data: dict):
    return facade.update_program(program_id, data)


@router.post("/admin/enrolments/override")
def enrol_override(data: dict):
    return facade.enrol_override(data["studentId"], data["classListingId"])


@router.put("/admin/grades/{grade_id}/approve")
def approve_grade(grade_id: int):
    return facade.approve_grade(grade_id)


@router.put("/admin/change-requests/{request_id}/approve")
def approve_change_request(request_id: int):
    return facade.approve_change_request(request_id)


@router.get("/admin/reports/enrolment")
def enrolment_report(department: str | None = None, semester: str | None = None):
    return facade.enrolment_report({"department": department, "semester": semester})


@router.get("/admin/reports/workload")
def workload_report(department: str | None = None, semester: str | None = None):
    return facade.workload_report({"department": department, "semester": semester})


@router.get("/admin/reports/popularity")
def popularity_report(department: str | None = None, semester: str | None = None):
    return facade.popularity_report({"department": department, "semester": semester})


@router.get("/admin/reports/capacity")
def capacity_report(department: str | None = None, semester: str | None = None):
    return facade.capacity_report({"department": department, "semester": semester})


@router.get("/admin/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)