from shared.events import subscribe
from shared.database import get_db
from modules.user.logic import get_student_advisor
from modules.course.logic import get_program_required_course_ids
from datetime import datetime

def handle_enrolment_dropped(payload: dict) -> None:
    student_id = payload["student_id"]
    course_id = payload["course_id"]
    promoted_student_id = payload.get("promoted_student_id")

    if promoted_student_id:
        _create_notification(
            promoted_student_id,
            "A spot has opened up in a class you were waitlisted for. You have been enrolled."
        )

    student = _get_student_basic(student_id)
    if student and student.get("program_id"):
        required_ids = get_program_required_course_ids(student["program_id"])
        if course_id in required_ids:
            advisor_id = get_student_advisor(student_id)
            if advisor_id:
                _create_notification(
                    advisor_id,
                    f"Your advisee (student ID {student_id}) has dropped a required course."
                )

def handle_enrolment_confirmed(payload: dict) -> None:
    pass

def handle_grade_approved(payload: dict) -> None:
    pass

def handle_system_error(payload: dict) -> None:
    _notify_all_admins(f"System error in {payload['module']}: {payload['message']}")

def _create_notification(user_id: int, message: str) -> None:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO notifications (user_id, message, created_at, read) VALUES (?, ?, ?, 0)",
            (user_id, message, datetime.now().isoformat())
        )
        conn.commit()

def _get_student_basic(student_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT program_id FROM students WHERE user_id = ?", (student_id,)
        ).fetchone()
        return dict(row) if row else None

def _notify_all_admins(message: str) -> None:
    with get_db() as conn:
        admins = conn.execute(
            "SELECT id FROM users WHERE role = 'admin' AND is_active = 1"
        ).fetchall()
        for admin in admins:
            conn.execute(
                "INSERT INTO notifications (user_id, message, created_at, read) VALUES (?, ?, ?, 0)",
                (admin["id"], message, datetime.now().isoformat())
            )
        conn.commit()

subscribe("enrolment.dropped",    handle_enrolment_dropped)
subscribe("enrolment.confirmed",  handle_enrolment_confirmed)
subscribe("grade.approved",       handle_grade_approved)
subscribe("system.error",         handle_system_error)