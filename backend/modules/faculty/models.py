"""
faculty/models.py

Pydantic schemas for the faculty facade's request bodies.
"""

from pydantic import BaseModel
from typing import List


class GradeBody(BaseModel):
    enrolment_id: int
    value: str


class BatchGradeBody(BaseModel):
    class_listing_id: int
    grades: List[GradeBody]


class ChangeRequestBody(BaseModel):
    class_listing_id: int
    change_type: str
    details: str