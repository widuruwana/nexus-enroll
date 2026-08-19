"""
backend/modules/grading/repository.py

Data access layer for the grading module.
Only reads and writes the grades table, plus one read of enrolments
needed to resolve student_id when approving a grade.
No business logic here — only SQL.
"""

from shared.database import get_db
from datetime import datetime


def insert_grade(enrolment_id: int, value: str) -> dict:
    with get_db() as conn:
        cursor = conn.cursor()
        submitted_at = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO grades (enrolment_id, value, state, submitted_at) VALUES (?, ?, 'Pending', ?)",
            (enrolment_id, value, submitted_at)
        )
        grade_id = cursor.lastrowid
        conn.commit()
        return fetch_grade(grade_id)


def fetch_grade(grade_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM grades WHERE id = ?", (grade_id,)).fetchone()
        return dict(row) if row else None


def fetch_grade_by_enrolment(enrolment_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM grades WHERE enrolment_id = ?", (enrolment_id,)).fetchone()
        return dict(row) if row else None


def update_grade_state(grade_id: int, state: str, approved_at: str) -> None:
    with get_db() as conn:
        conn.execute(
            "UPDATE grades SET state = ?, approved_at = ? WHERE id = ?",
            (state, approved_at, grade_id)
        )
        conn.commit()


def fetch_enrolment(enrolment_id: int) -> dict | None:
    """
    Fetches a single enrolment row by ID.
    Used by approve_grade() in logic.py to resolve student_id
    before calling user.logic.mark_course_completed().
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM enrolments WHERE id = ?",
            (enrolment_id,)
        ).fetchone()
        return dict(row) if row else None


def fetch_pending_grades() -> list:
    """
    Returns all grades in the Pending state, joined with the student's
    name and the course/class-listing they belong to. Used by the admin
    approvals UI so grade ids don't have to be looked up manually
    (e.g. via the faculty roster) before approving one.
    """
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT g.id as grade_id, g.value, g.state, g.submitted_at,
                   e.id as enrolment_id, u.name as student_name,
                   c.name as course_name, c.course_number,
                   cl.id as class_listing_id, cl.semester
            FROM grades g
            JOIN enrolments e ON g.enrolment_id = e.id
            JOIN users u ON e.student_id = u.id
            JOIN class_listings cl ON e.class_listing_id = cl.id
            JOIN courses c ON cl.course_id = c.id
            WHERE g.state = 'Pending'
            ORDER BY g.submitted_at ASC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def fetch_enrolments_for_class_listing(class_listing_id: int) -> list:
    """
    Returns enrolled students for a ClassListing joined with their grade,
    if one exists. Used to build the roster response.
    """
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT e.id as enrolment_id, e.student_id, u.name, u.email,
                   g.id as grade_id, g.value as grade, g.state as grade_state
            FROM enrolments e
            JOIN users u ON e.student_id = u.id
            LEFT JOIN grades g ON e.id = g.enrolment_id
            WHERE e.class_listing_id = ? AND e.status = 'enrolled'
            """,
            (class_listing_id,)
        ).fetchall()
        return [dict(row) for row in rows]

