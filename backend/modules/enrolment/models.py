"""
backend/modules/enrolment/models.py

Pydantic request and response schemas for the enrolment module.
These define the JSON shapes for the API layer only.
No business logic here.
"""

from pydantic import BaseModel
from typing import Optional


class EnrolRequest(BaseModel):
    student_id: int
    class_listing_id: int


class OverrideRequest(BaseModel):
    student_id: int
    class_listing_id: int
    admin_id: int


class EnrolResponse(BaseModel):
    id: int
    student_id: int
    class_listing_id: int
    status: str
    waitlist_position: Optional[int] = None
    enrolled_at: str


class DropResponse(BaseModel):
    message: str
    enrolment_id: int
    class_listing_id: int
    waitlist_promoted_student_id: Optional[int] = None


class ScheduleItem(BaseModel):
    enrolment_id: int
    class_listing_id: int
    course_name: str
    course_number: str
    instructor_name: str
    semester: str
    schedule: str
    room: str
    status: str
    waitlist_position: Optional[int] = None
    enrolled_at: str


class ScheduleResponse(BaseModel):
    student_id: int
    enrolments: list[ScheduleItem]