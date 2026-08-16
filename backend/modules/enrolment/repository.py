"""
backend/modules/enrolment/repository.py

Data access layer for the enrolment module.
Only reads and writes the enrolments table.
No business logic here — only SQL.
"""

from datetime import datetime
from shared.database import get_db


def create_enrolment(
    student_id: int,
    class_listing_id: int,
    status: str,
    waitlist_position: int | None = None
) -> dict:
    """
    Inserts a new enrolment row and returns it as a dict.
    status: "enrolled" | "waitlisted"
    waitlist_position: set only when status is "waitlisted"
    """
    timestamp = datetime.now().isoformat()
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO enrolments (student_id, class_listing_id, status, waitlist_position, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, class_listing_id, status, waitlist_position, timestamp)
        )
        conn.commit()
        return get_enrolment(cursor.lastrowid)


def get_enrolment(enrolment_id: int) -> dict:
    """
    Fetches a single enrolment by ID.
    Raises KeyError if not found — caller should handle this.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM enrolments WHERE id = ?",
            (enrolment_id,)
        ).fetchone()
        if not row:
            return None
        return dict(row)


def get_enrolments_for_student(student_id: int) -> list:
    """
    Returns all enrolments for a student, including dropped ones.
    Used by get_student_schedule() in logic.py.
    """
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM enrolments WHERE student_id = ? ORDER BY timestamp DESC",
            (student_id,)
        ).fetchall()
        return [dict(row) for row in rows]


def get_enrolments_for_class_listing(
    class_listing_id: int,
    status: str | None = None
) -> list:
    """
    Returns enrolments for a ClassListing, optionally filtered by status.
    Used to check if a student is already enrolled and to find waitlisted students.
    """
    with get_db() as conn:
        if status:
            rows = conn.execute(
                "SELECT * FROM enrolments WHERE class_listing_id = ? AND status = ?",
                (class_listing_id, status)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM enrolments WHERE class_listing_id = ?",
                (class_listing_id,)
            ).fetchall()
        return [dict(row) for row in rows]


def get_enrolment_for_student_and_listing(
    student_id: int,
    class_listing_id: int
) -> dict | None:
    """
    Checks if a student already has an enrolment (any status) for a ClassListing.
    Used for conflict detection in logic.py before creating a new enrolment.
    """
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT * FROM enrolments
            WHERE student_id = ? AND class_listing_id = ?
            AND status IN ('enrolled', 'waitlisted')
            """,
            (student_id, class_listing_id)
        ).fetchone()
        return dict(row) if row else None


def update_enrolment_status(
    enrolment_id: int,
    status: str,
    waitlist_position: int | None = None
) -> None:
    """
    Updates the status and optionally the waitlist_position of an enrolment.
    Used by drop() and waitlist promotion in logic.py.
    """
    with get_db() as conn:
        conn.execute(
            "UPDATE enrolments SET status = ?, waitlist_position = ? WHERE id = ?",
            (status, waitlist_position, enrolment_id)
        )
        conn.commit()


def get_next_waitlisted(class_listing_id: int) -> dict | None:
    """
    Returns the waitlisted enrolment with the lowest waitlist_position
    for the given ClassListing. Returns None if no waitlisted students.
    Used during drop() to promote the next student in line.
    """
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT * FROM enrolments
            WHERE class_listing_id = ? AND status = 'waitlisted'
            ORDER BY waitlist_position ASC
            LIMIT 1
            """,
            (class_listing_id,)
        ).fetchone()
        return dict(row) if row else None


def get_max_waitlist_position(class_listing_id: int) -> int:
    """
    Returns the current highest waitlist_position for a ClassListing.
    Used to assign the next position when a student joins the waitlist.
    Returns 0 if no waitlisted students exist.
    """
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT MAX(waitlist_position) as max_pos FROM enrolments
            WHERE class_listing_id = ? AND status = 'waitlisted'
            """,
            (class_listing_id,)
        ).fetchone()
        return row["max_pos"] or 0


def increment_enrolled_count(class_listing_id: int, conn) -> None:
    """
    Increments enrolled_count on the class_listings table by 1.
    Must be called inside an existing transaction (pass the conn in).
    """
    conn.execute(
        "UPDATE class_listings SET enrolled_count = enrolled_count + 1 WHERE id = ?",
        (class_listing_id,)
    )


def decrement_enrolled_count(class_listing_id: int, conn) -> None:
    """
    Decrements enrolled_count on the class_listings table by 1.
    Must be called inside an existing transaction (pass the conn in).
    """
    conn.execute(
        "UPDATE class_listings SET enrolled_count = enrolled_count - 1 WHERE id = ?",
        (class_listing_id,)
    )