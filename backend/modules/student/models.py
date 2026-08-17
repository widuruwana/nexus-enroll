"""
student/models.py

Pydantic schemas for the student facade's request bodies.
"""

from pydantic import BaseModel


class EnrolBody(BaseModel):
    class_listing_id: int