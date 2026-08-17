"""
backend/modules/enrolment/logic.py

Business logic for the enrolment module.
All enrolment rules, transactions, and cross-module calls live here.
No SQL here — all data access goes through repository.py.
No HTTP here — all routing goes through router.py.
"""

from datetime import datetime
from shared.database import get_db
from shared.events import publish
from shared.exceptions import ValidationError, ConflictError, NotFoundError

from modules.enrolment.strategies import (
    PrerequisiteCheck,
    CapacityCheck,
    TimeConflictCheck
)
from modules.enrolment import repository


def enrol(student_id: int, class_listing_id: int) -> dict:
    """
    Enrols a student into a ClassListing.

    Runs the full validation strategy chain in order:
    1. PrerequisiteCheck — hard rejection if prerequisites missing
    2. TimeConflictCheck — hard rejection if schedule conflict
    3. CapacityCheck — determines enrolled vs waitlisted (never rejects)

    If all pass and the class is not full: creates Enrolment with status="enrolled".
    If all pass but the class is full: creates Enrolment with status="waitlisted".

    Strategy pattern: adding a new validation rule = add a new strategy class
    in strategies.py and append it to the validators list below. No changes here.
    """
    # Check already enrolled or waitlisted
    existing = repository.get_enrolment_for_student_and_listing(student_id, class_listing_id)
    if existing:
        raise ConflictError("Student is already enrolled or waitlisted for this ClassListing.")

    # Run validation strategy chain
    # CapacityCheck always passes — capacity outcome is determined below
    validators = [PrerequisiteCheck(), TimeConflictCheck(), CapacityCheck()]

    for validator in validators:
        passed, reason = validator.validate(student_id, class_listing_id)
        if not passed:
            raise ValidationError(reason, f"Enrolment validation failed: {reason}")

    # Determine enrolled vs waitlisted based on capacity
    from modules.course.logic import get_class_listing
    class_listing = get_class_listing(class_listing_id)

    if class_listing.is_full():
        # Waitlist the student
        next_position = repository.get_max_waitlist_position(class_listing_id) + 1
        enrolment = repository.create_enrolment(
            student_id=student_id,
            class_listing_id=class_listing_id,
            status="waitlisted",
            waitlist_position=next_position
        )
    else:
        # Enrol the student inside a transaction
        with get_db() as conn:
            timestamp = datetime.now().isoformat()
            cursor = conn.execute(
                """
                INSERT INTO enrolments (student_id, class_listing_id, status, waitlist_position, timestamp)
                VALUES (?, ?, 'enrolled', NULL, ?)
                """,
                (student_id, class_listing_id, timestamp)
            )
            repository.increment_enrolled_count(class_listing_id, conn)
            conn.commit()
            enrolment = repository.get_enrolment(cursor.lastrowid)

    publish("enrolment.confirmed", {
        "enrolment_id": enrolment["id"],
        "student_id": student_id,
        "class_listing_id": class_listing_id
    })

    return enrolment


def drop(enrolment_id: int) -> dict:
    """
    Drops a student from a ClassListing.

    Runs as a single SQLite transaction:
    - Mark enrolment as dropped
    - Decrement ClassListing.enrolled_count
    - Promote the next waitlisted student if one exists
    - All steps succeed or all roll back

    Publishes enrolment.dropped event after the transaction commits.
    Notification module handles alerting the promoted student and advisor.
    """
    enrolment = repository.get_enrolment(enrolment_id)
    if not enrolment:
        raise NotFoundError("Enrolment", enrolment_id)
    if enrolment["status"] == "dropped":
        raise ValidationError("already_dropped", "This enrolment has already been dropped.")

    class_listing_id = enrolment["class_listing_id"]
    student_id = enrolment["student_id"]
    promoted_student_id = None

    # Fetch course_id for the event payload
    from modules.course.logic import get_class_listing
    class_listing = get_class_listing(class_listing_id)
    course_id = class_listing.course_id

    # Run the full drop + waitlist promotion as one transaction
    with get_db() as conn:
        # 1. Mark as dropped
        conn.execute(
            "UPDATE enrolments SET status = 'dropped', waitlist_position = NULL WHERE id = ?",
            (enrolment_id,)
        )

        # 2. Decrement capacity / promote waitlist only if we freed a seat
        if enrolment["status"] == "enrolled":
            repository.decrement_enrolled_count(class_listing_id, conn)

            # 3. Promote next waitlisted student if one exists
            next_waitlisted = conn.execute(
                """
                SELECT * FROM enrolments
                WHERE class_listing_id = ? AND status = 'waitlisted'
                ORDER BY waitlist_position ASC
                LIMIT 1
                """,
                (class_listing_id,)
            ).fetchone()

            if next_waitlisted:
                promoted_student_id = next_waitlisted["student_id"]
                conn.execute(
                    "UPDATE enrolments SET status = 'enrolled', waitlist_position = NULL WHERE id = ?",
                    (next_waitlisted["id"],)
                )
                repository.increment_enrolled_count(class_listing_id, conn)
        conn.commit()

    publish("enrolment.dropped", {
        "enrolment_id": enrolment_id,
        "student_id": student_id,
        "class_listing_id": class_listing_id,
        "course_id": course_id,
        "promoted_student_id": promoted_student_id
    })

    return {
        "message": "Enrolment dropped.",
        "enrolment_id": enrolment_id,
        "class_listing_id": class_listing_id,
        "waitlist_promoted_student_id": promoted_student_id
    }


def enrol_override(student_id: int, class_listing_id: int, admin_id: int) -> dict:
    """
    Admin force-adds a student into a ClassListing.
    Skips the full validation strategy chain.
    Increments enrolled_count even if the class is over capacity.
    Does NOT trigger waitlist promotion.
    Does NOT publish enrolment.dropped.
    """
    with get_db() as conn:
        timestamp = datetime.now().isoformat()
        cursor = conn.execute(
            """
            INSERT INTO enrolments (student_id, class_listing_id, status, waitlist_position, timestamp)
            VALUES (?, ?, 'enrolled', NULL, ?)
            """,
            (student_id, class_listing_id, timestamp)
        )
        repository.increment_enrolled_count(class_listing_id, conn)
        conn.commit()
        enrolment = repository.get_enrolment(cursor.lastrowid)

    result = dict(enrolment)
    result["override"] = True
    return result


def get_student_schedule(student_id: int) -> list:
    """
    Returns all enrolments for a student with ClassListing and Course details joined.
    Includes enrolled, waitlisted, and dropped enrolments so the student can
    see their full history.
    """
    from modules.course.logic import get_class_listing, get_course
    from modules.user.logic import get_student

    # Verify student exists
    get_student(student_id)

    enrolments = repository.get_enrolments_for_student(student_id)
    schedule = []

    for enrolment in enrolments:
        try:
            listing = get_class_listing(enrolment["class_listing_id"])
            course = get_course(listing.course_id)

            # Fetch instructor name from users table
            with get_db() as conn:
                instructor = conn.execute(
                    "SELECT name FROM users WHERE id = ?",
                    (listing.instructor_id,)
                ).fetchone()
                instructor_name = instructor["name"] if instructor else "Unknown"

            schedule.append({
                "enrolment_id": enrolment["id"],
                "class_listing_id": enrolment["class_listing_id"],
                "course_name": course.name,
                "course_number": course.course_number,
                "instructor_name": instructor_name,
                "semester": listing.semester,
                "schedule": listing.schedule,
                "room": listing.room,
                "status": enrolment["status"],
                "waitlist_position": enrolment["waitlist_position"],
                "enrolled_at": enrolment["timestamp"]
            })
        except Exception:
            # If a ClassListing or Course no longer exists, skip it gracefully
            continue

    return schedule

def get_enrolment_by_id(enrolment_id: int) -> dict:
    """
    Fetches a single enrolment by id, raising NotFoundError if it does
    not exist. Used by student/facade.py to verify ownership before
    allowing a drop.
    """
    enrolment = repository.get_enrolment(enrolment_id)
    if not enrolment:
        raise NotFoundError("Enrolment", enrolment_id)
    return enrolment