"""
user/factory.py

Factory Method pattern implementation for user creation.
"""

from shared.entities import User, Student, Faculty, Admin
from shared.exceptions import ValidationError

class UserFactory:
    def create_user(self, data: dict) -> User:
        raise NotImplementedError()

class ConcreteUserFactory(UserFactory):
    def create_user(self, data: dict) -> User:
        role = data.get("role")

        if role == "student":
            return Student(
                id=data.get("id", 0),
                name=data["name"],
                email=data["email"],
                program_id=data.get("program_id"),
                advisor_id=data.get("advisor_id"),
                completed_courses=data.get("completed_courses", [])
            )
        elif role == "faculty":
            return Faculty(
                id=data.get("id", 0),
                name=data["name"],
                email=data["email"],
                department=data.get("department", "")
            )
        elif role == "admin":
            return Admin(
                id=data.get("id", 0),
                name=data["name"],
                email=data["email"]
            )
        else:
            raise ValidationError("invalid_role", f"Unknown role: {role}")