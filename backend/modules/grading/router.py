"""
backend/modules/grading/router.py

FastAPI HTTP endpoints for the grading module.
Mounted at root (no prefix) in main.py, so paths here are the full paths.
Only handles HTTP concerns — parsing requests, calling logic, catching
exceptions, and returning responses. No business logic here.
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from modules.grading import logic
from modules.grading.models import GradeSubmit, BatchGradeSubmit
from shared.exceptions import ValidationError, ConflictError, NotFoundError, InvalidStateTransitionError

router = APIRouter()


@router.get("/rosters/{class_listing_id}")
def get_roster_endpoint(class_listing_id: int):
    try:
        return logic.get_roster(class_listing_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.post("/grades", status_code=201)
def submit_grade_endpoint(data: GradeSubmit):
    try:
        result = logic.submit_grade(data.enrolment_id, data.value)
        return JSONResponse(status_code=201, content=result)
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.post("/grades/batch")
def submit_batch_grades_endpoint(data: BatchGradeSubmit):
    # No try/except needed here — submit_batch_grades() catches per-item
    # errors internally and reports them in the "errors" list rather than
    # raising. This endpoint always returns 200 with saved/errors split.
    return logic.submit_batch_grades(data.class_listing_id, data.grades)


@router.put("/grades/{id}/approve")
def approve_grade_endpoint(id: int):
    try:
        return logic.approve_grade(id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})
    except InvalidStateTransitionError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})

