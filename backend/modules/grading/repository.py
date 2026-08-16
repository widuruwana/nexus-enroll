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

def fetch_grade(grade_id: int) -> dict:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM grades WHERE id = ?", (grade_id,)).fetchone()
        return dict(row) if row else None

def fetch_grade_by_enrolment(enrolment_id: int) -> dict:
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

def fetch_enrolments_for_class_listing(class_listing_id: int) -> list:
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT e.id as enrolment_id, e.student_id, u.name, u.email, g.value as grade, g.state as grade_state 
            FROM enrolments e
            JOIN users u ON e.student_id = u.id
            LEFT JOIN grades g ON e.id = g.enrolment_id
            WHERE e.class_listing_id = ? AND e.status = 'enrolled'
            """, 
            (class_listing_id,)
        ).fetchall()
        return [dict(row) for row in rows]