"""
faculty/router.py

HTTP routing layer for the faculty facade.
"""

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse

from . import facade
from .models import GradeBody, BatchGradeBody, ChangeRequestBody
from shared.exceptions import ValidationError, ConflictError, NotFoundError

router = APIRouter()


@router.get("/roster/{class_listing_id}")
def get_roster(class_listing_id: int):
    try:
        return facade.get_roster(class_listing_id)
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.post("/grades", status_code=201)
def submit_grade(body: GradeBody):
    try:
        return facade.submit_grade(body.enrolment_id, body.value)
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})


@router.post("/grades/batch")
def submit_batch_grades(body: BatchGradeBody):
    # body.grades is a list of real GradeBody instances (Pydantic objects),
    # not dicts — this is what makes grading.logic's g.enrolment_id / g.value
    # attribute access work correctly. Previously this endpoint took a raw
    # dict and passed plain JSON dicts through, which crashed immediately.
    return facade.submit_batch_grades(body.class_listing_id, body.grades)


@router.post("/change-requests", status_code=201)
def submit_change_request(body: ChangeRequestBody, x_user_id: int = Header(...)):
    try:
        return facade.submit_change_request(
            x_user_id, body.class_listing_id, body.change_type, body.details
        )
    except NotFoundError as e:
        return JSONResponse(status_code=404, content={"error": str(e)})


@router.get("/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)
