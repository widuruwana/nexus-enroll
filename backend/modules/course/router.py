from fastapi import APIRouter, Depends, status
from typing import List, Optional
from backend.modules.course import logic, reporting
from backend.modules.course.models import (
    CourseCreate, CourseUpdate, ClassListingCreate, ClassListingUpdate,
    ProgramCreate, ProgramUpdate, ChangeRequestCreate
)

router = APIRouter(tags=["Course Module"])

@router.get("/courses", response_model=List[dict])
def search_courses(
    department: Optional[str] = None,
    course_number: Optional[str] = None,
    keyword: Optional[str] = None,
    instructor_id: Optional[int] = None,
    semester: Optional[str] = None
):
    return logic.search_courses(department, course_number, keyword, instructor_id, semester)

@router.get("/courses/{id}", response_model=dict)
def get_course(id: int):
    return logic.get_course(id)

@router.post("/courses", status_code=status.HTTP_201_CREATED, response_model=dict)
def create_course(data: CourseCreate):
    return logic.create_course(data.dict())

@router.put("/courses/{id}", response_model=dict)
def update_course(id: int, data: CourseUpdate):
    return logic.update_course(id, data.dict(exclude_unset=True))

@router.delete("/courses/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(id: int):
    logic.delete_course(id)

@router.post("/class-listings", status_code=status.HTTP_201_CREATED, response_model=dict)
def create_class_listing(data: ClassListingCreate):
    return logic.create_class_listing(data.dict())

@router.put("/class-listings/{id}", response_model=dict)
def update_class_listing(id: int, data: ClassListingUpdate):
    return logic.update_class_listing(id, data.dict(exclude_unset=True))

@router.delete("/class-listings/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class_listing(id: int):
    logic.delete_class_listing(id)

@router.get("/programs", response_model=List[dict])
def list_programs():
    return logic.list_programs()

@router.post("/programs", status_code=status.HTTP_201_CREATED, response_model=dict)
def create_program(data: ProgramCreate):
    return logic.create_program(data.dict())

@router.put("/programs/{id}", response_model=dict)
def update_program(id: int, data: ProgramUpdate):
    return logic.update_program(id, data.dict(exclude_unset=True))

@router.post("/course-change-requests", status_code=status.HTTP_201_CREATED, response_model=dict)
def submit_change_request(data: ChangeRequestCreate):
    return logic.submit_change_request(data.faculty_id, data.class_listing_id, data.change_type, data.details)

@router.put("/course-change-requests/{id}/approve", response_model=dict)
def approve_change_request(id: int):
    return logic.approve_change_request(id)

@router.get("/reports/enrolment", response_model=List[dict])
def enrolment_report(department: Optional[str] = None, semester: Optional[str] = None):
    return reporting.enrolment_report(department, semester)

@router.get("/reports/workload", response_model=List[dict])
def workload_report(semester: Optional[str] = None):
    return reporting.workload_report(semester)

@router.get("/reports/popularity", response_model=List[dict])
def popularity_report():
    return reporting.popularity_report()

@router.get("/reports/capacity", response_model=List[dict])
def capacity_report(threshold: float, department: Optional[str] = None):
    return reporting.capacity_report(threshold, department)