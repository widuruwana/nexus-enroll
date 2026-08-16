from pydantic import BaseModel
from typing import Optional, List

class GradeSubmit(BaseModel):
    enrolment_id: int
    value: str

class BatchGradeSubmit(BaseModel):
    class_listing_id: int
    grades: List[GradeSubmit]

class GradeResponse(BaseModel):
    id: int
    enrolment_id: int
    value: str
    state: str
    submitted_at: str
    approved_at: Optional[str] = None

class RosterStudent(BaseModel):
    student_id: int
    name: str
    email: str
    enrolment_id: int
    grade: Optional[str] = None
    grade_state: Optional[str] = None

class RosterResponse(BaseModel):
    class_listing_id: int
    course_name: str
    course_number: str
    semester: str
    students: List[RosterStudent]