from fastapi import APIRouter, Header
from . import facade

router = APIRouter()


@router.get("/roster/{class_listing_id}")
def get_roster(class_listing_id: int):
    return facade.get_roster(class_listing_id)


@router.post("/grades")
def submit_grade(data: dict):
    return facade.submit_grade(data["studentId"], data["classListingId"], data["grade"])


@router.post("/grades/batch")
def submit_batch_grade(data: dict):
    return facade.submit_batch_grades(data["classListingId"], data["grades"])


@router.post("/change-requests")
def submit_change_request(data: dict):
    return facade.submit_change_request(data["courseId"], data["changes"])


@router.get("/notifications")
def get_notifications(x_user_id: int = Header(...)):
    return facade.get_notifications(x_user_id)