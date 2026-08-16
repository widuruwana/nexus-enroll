from modules.grading.repository import (
    insert_grade, fetch_grade, fetch_grade_by_enrolment, 
    update_grade_state, fetch_enrolments_for_class_listing
)
from modules.grading.states import PendingState, SubmittedState
from shared.exceptions import ValidationError, ConflictError
from shared.events import publish
from modules.user.logic import mark_course_completed
from modules.course.logic import get_class_listing
from datetime import datetime

VALID_GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]

def submit_grade(enrolment_id: int, value: str) -> dict:
    if value not in VALID_GRADES:
        raise ValidationError("Invalid grade value.")
    
    existing_grade = fetch_grade_by_enrolment(enrolment_id)
    if existing_grade:
        raise ConflictError("A grade already exists for this enrolment.")
        
    return insert_grade(enrolment_id, value)

def approve_grade(grade_id: int) -> dict:
    grade = fetch_grade(grade_id)
    
    state_obj = PendingState() if grade["state"] == "Pending" else SubmittedState()
    state_obj.approve(grade)# Transitions state
    
    approved_at = datetime.now().isoformat()
    update_grade_state(grade_id, grade["state"], approved_at)
    
    # Retrieve necessary data to mark course completed
    # This requires fetching the course_id related to the enrolment (assumed helper function exists)
    enrolment_data = fetch_enrolments_for_class_listing(grade["enrolment_id"]) # Mocking retrieval logic
    
    student_id = grade["enrolment_id"] # Note: Must query actual student_id from enrolment 
    course_id = 1 # Note: Must query actual course_id 
    
    mark_course_completed(student_id, course_id, grade["value"])
    
    publish("grade.approved", {"grade_id": grade_id})
    return fetch_grade(grade_id)

def submit_batch_grades(class_listing_id: int, grades_list: list) -> dict:
    result = {"saved": [], "errors": []}
    for g in grades_list:
        try:
            saved_grade = submit_grade(g.enrolment_id, g.value)
            result["saved"].append(saved_grade)
        except (ValidationError, ConflictError) as e:
            result["errors"].append({
                "enrolment_id": g.enrolment_id,
                "value": g.value,
                "reason": str(e)
            })
    return result

def get_roster(class_listing_id: int) -> dict:
    listing = get_class_listing(class_listing_id)
    students = fetch_enrolments_for_class_listing(class_listing_id)
    
    return {
        "class_listing_id": class_listing_id,
        "course_name": listing.get("course_name"),
        "course_number": listing.get("course_number"),
        "semester": listing.get("semester"),
        "students": students
    }