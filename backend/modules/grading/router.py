from fastapi import APIRouter
from modules.grading import logic
from modules.grading.models import GradeSubmit, BatchGradeSubmit

router = APIRouter()

@router.get("/rosters/{class_listing_id}")
def get_roster_endpoint(class_listing_id: int):
    return logic.get_roster(class_listing_id)

@router.post("/grades")
def submit_grade_endpoint(data: GradeSubmit):
    return logic.submit_grade(data.enrolment_id, data.value)

@router.post("/grades/batch")
def submit_batch_grades_endpoint(data: BatchGradeSubmit):
    return logic.submit_batch_grades(data.class_listing_id, data.grades)

@router.put("/grades/{id}/approve")
def approve_grade_endpoint(id: int):
    return logic.approve_grade(id)