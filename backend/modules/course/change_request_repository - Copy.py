"""
course/change_request_repository.py

Database access for the course_change_requests table.
"""

from datetime import datetime
from shared.database import get_db


def insert_change_request(data: dict) -> dict:
    created_at = datetime.now().isoformat()

    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO course_change_requests
               (faculty_id, class_listing_id, change_type, details, status, created_at)
               VALUES (?, ?, ?, ?, 'Pending', ?)""",
            (data["faculty_id"], data["class_listing_id"],
             data["change_type"], data["details"], created_at)
        )
        request_id = cursor.lastrowid

    return fetch_change_request(request_id)


def fetch_change_request(request_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM course_change_requests WHERE id = ?", (request_id,)
        ).fetchone()
    return dict(row) if row else None


def fetch_pending_change_requests() -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM course_change_requests WHERE status = 'Pending'"
        ).fetchall()
    return [dict(row) for row in rows]


def update_change_request_status(request_id: int, status: str, approved_at) -> None:
    with get_db() as conn:
        conn.execute(
            "UPDATE course_change_requests SET status = ?, approved_at = ? WHERE id = ?",
            (status, approved_at, request_id)
        )