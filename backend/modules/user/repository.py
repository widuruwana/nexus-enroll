"""
user/repository.py

Database access layer for the user module.
All SQL for the user module lives here and nowhere else.
Tables used: users, students, faculty, programs, courses (read-only, for progress)
"""

import json
import sqlite3
from shared.database import get_db
from shared.exceptions import NotFoundError, ConflictError, ValidationError


def insert_user(data: dict) -> dict:
    try:
        with get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, role) VALUES (?, ?, ?)",
                (data["name"], data["email"], data["role"])
            )
            user_id = cursor.lastrowid

            if data["role"] == "student":
                conn.execute(
                    """INSERT INTO students
                       (user_id, program_id, advisor_id, completed_courses)
                       VALUES (?, ?, ?, ?)""",
                    (user_id,
                     data.get("program_id"),
                     data.get("advisor_id"),
                     json.dumps([]))
                )
            elif data["role"] == "faculty":
                conn.execute(
                    "INSERT INTO faculty (user_id, department) VALUES (?, ?)",
                    (user_id, data.get("department", ""))
                )

    except sqlite3.IntegrityError as e:
        # Distinguish a duplicate email (UNIQUE constraint) from an invalid
        # program_id/advisor_id reference (FOREIGN KEY constraint).
        # Previously this blindly raised ConflictError for any IntegrityError,
        # which mislabeled foreign key violations as email conflicts.
        if "UNIQUE constraint failed" in str(e):
            raise ConflictError("Email already in use.")
        raise ValidationError(
            "invalid_reference",
            f"program_id or advisor_id refers to a record that does not exist: {e}"
        )

    return fetch_user(user_id)


def fetch_user(user_id: int) -> dict:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

    if row is None:
        raise NotFoundError("User", user_id)

    result = dict(row)

    if result["role"] == "student":
        with get_db() as conn:
            student_row = conn.execute(
                "SELECT * FROM students WHERE user_id = ?", (user_id,)
            ).fetchone()
        if student_row:
            extra = dict(student_row)
            result["program_id"] = extra["program_id"]
            result["advisor_id"] = extra["advisor_id"]
            result["completed_courses"] = json.loads(
                extra["completed_courses"] or "[]"
            )

    elif result["role"] == "faculty":
        with get_db() as conn:
            faculty_row = conn.execute(
                "SELECT * FROM faculty WHERE user_id = ?", (user_id,)
            ).fetchone()
        if faculty_row:
            result["department"] = dict(faculty_row)["department"]

    return result


def fetch_user_by_email(email: str) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

    if row is None:
        return None

    return fetch_user(row["id"])


def update_user(user_id: int, data: dict) -> dict:
    fetch_user(user_id)

    if data.get("name"):
        with get_db() as conn:
            conn.execute(
                "UPDATE users SET name = ? WHERE id = ?",
                (data["name"], user_id)
            )

    if data.get("email"):
        try:
            with get_db() as conn:
                conn.execute(
                    "UPDATE users SET email = ? WHERE id = ?",
                    (data["email"], user_id)
                )
        except sqlite3.IntegrityError:
            raise ConflictError("Email already in use.")

    if data.get("program_id") is not None:
        try:
            with get_db() as conn:
                conn.execute(
                    "UPDATE students SET program_id = ? WHERE user_id = ?",
                    (data["program_id"], user_id)
                )
        except sqlite3.IntegrityError:
            raise ValidationError("invalid_reference", "program_id does not refer to an existing program.")

    # advisor_id was previously accepted by the UserUpdate model but
    # silently dropped here — the update would return 200 with nothing
    # actually changed. Fixed to match the model's contract.
    if data.get("advisor_id") is not None:
        try:
            with get_db() as conn:
                conn.execute(
                    "UPDATE students SET advisor_id = ? WHERE user_id = ?",
                    (data["advisor_id"], user_id)
                )
        except sqlite3.IntegrityError:
            raise ValidationError("invalid_reference", "advisor_id does not refer to an existing user.")

    return fetch_user(user_id)


def set_active(user_id: int, is_active: bool) -> None:
    fetch_user(user_id)

    with get_db() as conn:
        conn.execute(
            "UPDATE users SET is_active = ? WHERE id = ?",
            (1 if is_active else 0, user_id)
        )


def fetch_completed_courses(student_id: int) -> list:
    with get_db() as conn:
        row = conn.execute(
            "SELECT completed_courses FROM students WHERE user_id = ?",
            (student_id,)
        ).fetchone()

    if row is None:
        raise NotFoundError("Student", student_id)

    return json.loads(row["completed_courses"] or "[]")


def update_completed_courses(student_id: int, completed_courses: list) -> None:
    with get_db() as conn:
        conn.execute(
            "UPDATE students SET completed_courses = ? WHERE user_id = ?",
            (json.dumps(completed_courses), student_id)
        )


def fetch_program(program_id: int) -> dict | None:
    """
    Fetches a program row by ID.
    Used by get_progress() in logic.py.
    Moved here from logic.py — logic.py should never contain raw SQL.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM programs WHERE id = ?", (program_id,)
        ).fetchone()
        return dict(row) if row else None


def fetch_courses_by_ids(course_ids: list) -> dict:
    """
    Fetches multiple course rows (id, name, credits) given a list of ids.
    Returns a dict keyed by course_id for easy lookup.
    Used by get_progress() in logic.py.
    Moved here from logic.py — logic.py should never contain raw SQL.
    """
    if not course_ids:
        return {}

    placeholders = ",".join("?" for _ in course_ids)
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT id, name, credits FROM courses WHERE id IN ({placeholders})",
            course_ids
        ).fetchall()

    return {row["id"]: dict(row) for row in rows}
