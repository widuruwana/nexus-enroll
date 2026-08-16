"""
user/logic.py

Business logic for the user module.
All rules and decisions for user accounts and academic progress live here.
"""

from shared.entities import Student
from shared.exceptions import NotFoundError, ValidationError
from shared.database import get_db
import json

from modules.user.factory import ConcreteUserFactory
from modules.user import repository

def create_user(data: dict) -> dict:
    factory = ConcreteUserFactory()
    factory.create_user(data)
    return repository.insert_user(data)

def get_user(user_id: int) -> dict:
    return repository.fetch_user(user_id)

def get_student(student_id: int) -> Student:
    data = repository.fetch_user(student_id)
    if data["role"] != "student":
        raise NotFoundError("Student", student_id)
    factory = ConcreteUserFactory()
    return factory.create_user(data)

def get_student_advisor(student_id: int) -> int | None:
    data = repository.fetch_user(student_id)
    return data.get("advisor_id")

def update_user(user_id: int, data: dict) -> dict:
    return repository.update_user(user_id, data)

def deactivate_user(user_id: int) -> None:
    repository.fetch_user(user_id)
    repository.set_active(user_id, False)

def login(email: str) -> dict:
    user = repository.fetch_user_by_email(email)
    if user is None:
        raise NotFoundError("User", 0)
    return user

def mark_course_completed(student_id: int, course_id: int, grade_value: str) -> None:
    courses = repository.fetch_completed_courses(student_id)

    for course in courses:
        if course["course_id"] == course_id:
            course["grade"] = grade_value
            repository.update_completed_courses(student_id, courses)
            return

    courses.append({"course_id": course_id, "grade": grade_value})
    repository.update_completed_courses(student_id, courses)

def get_progress(student_id: int) -> dict:
    #Validates the student
    student_data = repository.fetch_user(student_id)
    if student_data["role"] != "student":
        raise NotFoundError("Student", student_id)

    program_id = student_data.get("program_id")
    if program_id is None:
        raise ValidationError("no_program", "Student is not enrolled in a program.")

    #fetch program
    with get_db() as conn:
        program_row = conn.execute(
            "SELECT * FROM programs WHERE id = ?", (program_id,)
        ).fetchone()

    if program_row is None:
        raise NotFoundError("Program", program_id)

    #put completed course IDs in a new list
    program = dict(program_row)
    required_ids = json.loads(program["required_course_ids"] or "[]")
    completed = student_data.get("completed_courses", [])
    completed_ids = [c["course_id"] for c in completed]

    #get completed courses details
    with get_db() as conn:
        completed_courses_detail = []
        remaining_courses_detail = []

        for cid in completed_ids:
            row = conn.execute(
                "SELECT id, name, credits FROM courses WHERE id = ?", (cid,)
            ).fetchone()
            if row:
                grade = next(
                    (c["grade"] for c in completed if c["course_id"] == cid), None
                )
                completed_courses_detail.append({
                    "course_id": row["id"],
                    "course_name": row["name"],
                    "credits": row["credits"],
                    "grade": grade
                })

        #fetch remaining courses        
        for cid in required_ids:
            if cid not in completed_ids:
                row = conn.execute(
                    "SELECT id, name, credits FROM courses WHERE id = ?", (cid,)
                ).fetchone()
                if row:
                    remaining_courses_detail.append({
                        "course_id": row["id"],
                        "course_name": row["name"],
                        "credits": row["credits"]
                    })

    total_completed = sum(c["credits"] for c in completed_courses_detail)

    return {
        "student_id": student_id,
        "program_id": program_id,
        "program_name": program["name"],
        "completed_courses": completed_courses_detail,
        "remaining_courses": remaining_courses_detail,
        "total_credits_completed": total_completed,
        "total_credits_required": program["total_credits"]
    }