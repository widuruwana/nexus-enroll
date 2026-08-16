from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CourseCreate(BaseModel):
    name: str
    course_number: str
    department: str
    description: str
    credits: int
    prerquisite_ids: List[int] = []

class CourseUpdate(BaseModel):
    name: Optional[str] = None
    course_number: Optional[str] = None
    department: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = None
    prerequisite_ids: Optional[List[int]] = None

class ClassListingCreate(BaseModel):
    course_id: int
    instructor_id: int
    semester: str
    schedule: str
    room: str
    capacity: str

class ClassListingUpdate(BaseModel):
    instructor_id: Optional[int] = None
    semester: Optional[str] = None
    schedule: Optional[str] = None
    room: Optional[str] = None
    capacity: Optional[int] = None

class ProgramCreate(BaseModel):
    name: str
    total_credits: int
    required_course_ids: List[int]

class ProgramUpdate(BaseModel):
    name: Optional[str] = None
    total_credits: Optional[int] = None
    required_course_ids: Optional[List[int]] = None

class ChangeRequestCreate(BaseModel):
    faculty_id: int
    class_listing_id: int
    change_type: str
    details: str

class ClassListingResponse(BaseModel):
    id: int
    instructor_name: str
    semester: str
    schedule: str
    room: str
    capacity: int
    enrolled_count: int
    seats_available: int

class CourseResponse(BaseModel):
    id: int
    name: str
    course_number: str
    department: str
    description: str
    credits: int
    prerequisites: int
    class_listings: List[ClassListingResponse]