"""
course/course_repository.py

Database access for the courses table.
prerequisite_ids is stored as a JSON-encoded TEXT column directly on the
table, matching shared/database.py. No separate join table.
"""

import json
import sqlite3
from shared.database import get_db
from shared.exceptions import ConflictError


def insert_course(data: dict) -> dict:
    try:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO courses
                   (name, course_number, department, description, credits, prerequisite_ids)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (data["name"], data["course_number"], data["department"],
                 data["description"], data["credits"],
                 json.dumps(data.get("prerequisite_ids", [])))
            )
            course_id = cursor.lastrowid
    except sqlite3.IntegrityError as e:
        # Previously any IntegrityError here, regardless of actual cause,
        # was blamed on a duplicate course_number. A NOT NULL violation
        # (e.g. an empty department field) was mislabeled as "course
        # number already in use" — pointing at the wrong field entirely.
        if "UNIQUE constraint failed" in str(e) and "course_number" in str(e):
            raise ConflictError(f"Course number '{data['course_number']}' is already in use.")
        raise ConflictError(f"Could not create course: {e}")

    return fetch_course(course_id)


def fetch_course(course_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM courses WHERE id = ?", (course_id,)
        ).fetchone()

    if row is None:
        return None

    course = dict(row)
    course["prerequisite_ids"] = json.loads(course["prerequisite_ids"] or "[]")
    return course


def fetch_all_courses(filters: dict) -> list:
    """
    instructor_id and semester filter at the ClassListing level (a course
    has no instructor of its own), department/course_number/keyword filter
    at the Course level.
    """
    query = """
        SELECT DISTINCT c.id
        FROM courses c
        LEFT JOIN class_listings cl ON c.id = cl.course_id
        WHERE 1=1
    """
    params = []

    if filters.get("department"):
        query += " AND c.department = ?"
        params.append(filters["department"])
    if filters.get("course_number"):
        query += " AND c.course_number = ?"
        params.append(filters["course_number"])
    if filters.get("keyword"):
        query += " AND (c.name LIKE ? OR c.description LIKE ?)"
        params.extend([f"%{filters['keyword']}%", f"%{filters['keyword']}%"])
    if filters.get("instructor_id"):
        query += " AND cl.instructor_id = ?"
        params.append(filters["instructor_id"])
    if filters.get("semester"):
        query += " AND cl.semester = ?"
        params.append(filters["semester"])

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()

    return [fetch_course(row["id"]) for row in rows]


def update_course(course_id: int, data: dict) -> dict:
    fields = []
    params = []

    for key, value in data.items():
        if key == "prerequisite_ids":
            continue
        if value is not None:
            fields.append(f"{key} = ?")
            params.append(value)

    if "prerequisite_ids" in data and data["prerequisite_ids"] is not None:
        fields.append("prerequisite_ids = ?")
        params.append(json.dumps(data["prerequisite_ids"]))

    if fields:
        params.append(course_id)
        with get_db() as conn:
            conn.execute(f"UPDATE courses SET {', '.join(fields)} WHERE id = ?", params)

    return fetch_course(course_id)


def delete_course(course_id: int) -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))


def fetch_course_names_by_ids(course_ids: list) -> dict:
    """
    Returns {course_id: course_name} for a list of course ids.
    Used to resolve prerequisite names for the CourseResponse payload.
    """
    if not course_ids:
        return {}

    placeholders = ",".join("?" for _ in course_ids)
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT id, name FROM courses WHERE id IN ({placeholders})",
            course_ids
        ).fetchall()

    return {row["id"]: row["name"] for row in rows}
