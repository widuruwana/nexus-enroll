"""
course/class_listing_repository.py

Database access for the class_listings table.
"""

import sqlite3
from shared.database import get_db
from shared.exceptions import ConflictError


def insert_class_listing(data: dict) -> dict:
    try:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO class_listings
                   (course_id, instructor_id, semester, schedule, room, capacity, enrolled_count)
                   VALUES (?, ?, ?, ?, ?, ?, 0)""",
                (data["course_id"], data["instructor_id"], data["semester"],
                 data["schedule"], data["room"], data["capacity"])
            )
            listing_id = cursor.lastrowid
    except sqlite3.IntegrityError as e:
        if "FOREIGN KEY constraint failed" in str(e):
            raise ConflictError(
                "The given course_id or instructor_id does not refer to an existing record."
            )
        raise ConflictError(
            "A class listing with this course, instructor, semester, "
            "schedule, and room already exists."
        )

    return fetch_class_listing(listing_id)


def fetch_class_listing(class_listing_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM class_listings WHERE id = ?", (class_listing_id,)
        ).fetchone()
    return dict(row) if row else None


def fetch_class_listings_for_course(course_id: int) -> list:
    """Raw listing rows, no instructor name resolved. Used internally."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM class_listings WHERE course_id = ?", (course_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def fetch_class_listings_with_instructor_for_course(course_id: int) -> list:
    """
    Listing rows joined with the instructor's name, plus a computed
    seats_available field. Used for the rich CourseResponse payload.
    """
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT cl.*, u.name as instructor_name
            FROM class_listings cl
            JOIN users u ON cl.instructor_id = u.id
            WHERE cl.course_id = ?
            """,
            (course_id,)
        ).fetchall()

    results = []
    for row in rows:
        listing = dict(row)
        listing["seats_available"] = listing["capacity"] - listing["enrolled_count"]
        results.append(listing)
    return results


def update_class_listing(class_listing_id: int, data: dict) -> dict:
    fields = []
    params = []
    for key, value in data.items():
        if value is not None:
            fields.append(f"{key} = ?")
            params.append(value)

    if fields:
        params.append(class_listing_id)
        with get_db() as conn:
            conn.execute(
                f"UPDATE class_listings SET {', '.join(fields)} WHERE id = ?", params
            )

    return fetch_class_listing(class_listing_id)


def delete_class_listing(class_listing_id: int) -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM class_listings WHERE id = ?", (class_listing_id,))
        