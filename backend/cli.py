"""
backend/cli.py

Interactive command-line tool for creating and inspecting test data.
Calls the business logic layer directly — no HTTP, no Swagger, no CORS,
no headers to remember. This is the most reliable way to seed data for
manual testing.

Run with:
    cd backend
    python cli.py
"""

from shared.database import init_db
from shared.exceptions import (
    NotFoundError, ConflictError, ValidationError,
    ForbiddenError, InvalidStateTransitionError
)

from modules.user import logic as user_logic
from modules.course import logic as course_logic
from modules.enrolment import logic as enrolment_logic
from modules.grading import logic as grading_logic


def prompt(label, default=None):
    suffix = f" [{default}]" if default is not None else ""
    value = input(f"{label}{suffix}: ").strip()
    return value if value else default


def prompt_int(label, default=None):
    value = prompt(label, default)
    return int(value) if value not in (None, "") else None


def handle(fn):
    """Runs fn(), catches all the shared exception types, prints clean errors."""
    try:
        result = fn()
        print("\nSuccess:")
        print(result)
    except NotFoundError as e:
        print(f"\nNot found: {e}")
    except ConflictError as e:
        print(f"\nConflict: {e.message}")
    except ValidationError as e:
        print(f"\nInvalid: {e.message}")
    except ForbiddenError as e:
        print(f"\nForbidden: {e.message}")
    except InvalidStateTransitionError as e:
        print(f"\nInvalid state transition: {e}")
    except Exception as e:
        print(f"\nUnexpected error ({type(e).__name__}): {e}")


def create_user():
    role = prompt("Role (student/faculty/admin)")
    name = prompt("Name")
    email = prompt("Email")
    data = {"name": name, "email": email, "role": role}
    if role == "student":
        program_id = prompt_int("Program ID (blank for none)", "")
        advisor_id = prompt_int("Advisor ID (blank for none)", "")
        data["program_id"] = program_id
        data["advisor_id"] = advisor_id
    handle(lambda: user_logic.create_user(data))


def create_course():
    department = None
    while not department:
        department = prompt("Department (required)")
    data = {
        "name": prompt("Course name"),
        "course_number": prompt("Course number (e.g. CS101)"),
        "department": department,
        "description": prompt("Description", ""),
        "credits": prompt_int("Credits", "3"),
        "prerequisite_ids": []
    }
    prereqs = prompt("Prerequisite course IDs, comma separated (blank for none)", "")
    if prereqs:
        data["prerequisite_ids"] = [int(x.strip()) for x in prereqs.split(",")]
    handle(lambda: course_logic.create_course(data))


def create_class_listing():
    data = {
        "course_id": prompt_int("Course ID"),
        "instructor_id": prompt_int("Instructor (faculty) ID"),
        "semester": prompt("Semester", "S1 2026"),
        "schedule": prompt("Schedule", "Mon/Wed 9:00-10:30"),
        "room": prompt("Room", "301"),
        "capacity": prompt_int("Capacity", "30"),
    }
    handle(lambda: course_logic.create_class_listing(data))


def create_program():
    required = prompt("Required course IDs, comma separated")
    data = {
        "name": prompt("Program name"),
        "total_credits": prompt_int("Total credits"),
        "required_course_ids": [int(x.strip()) for x in required.split(",")] if required else []
    }
    handle(lambda: course_logic.create_program(data))


def enrol_student():
    student_id = prompt_int("Student ID")
    class_listing_id = prompt_int("Class Listing ID")
    handle(lambda: enrolment_logic.enrol(student_id, class_listing_id))


def drop_enrolment():
    enrolment_id = prompt_int("Enrolment ID")
    handle(lambda: enrolment_logic.drop(enrolment_id))


def override_enrol():
    student_id = prompt_int("Student ID")
    class_listing_id = prompt_int("Class Listing ID")
    admin_id = prompt_int("Admin ID")
    handle(lambda: enrolment_logic.enrol_override(student_id, class_listing_id, admin_id))


def submit_grade():
    enrolment_id = prompt_int("Enrolment ID")
    value = prompt("Grade value (e.g. A, B+, F)")
    handle(lambda: grading_logic.submit_grade(enrolment_id, value))


def approve_grade():
    grade_id = prompt_int("Grade ID")
    handle(lambda: grading_logic.approve_grade(grade_id))


def list_users():
    from shared.database import get_db
    with get_db() as conn:
        rows = conn.execute("SELECT id, name, email, role FROM users").fetchall()
    if not rows:
        print("\nNo users yet.")
        return
    print("\nUsers:")
    for r in rows:
        print(f"  id={r['id']:<4} {r['role']:<8} {r['name']:<20} {r['email']}")


def list_courses():
    from shared.database import get_db
    with get_db() as conn:
        rows = conn.execute("SELECT id, name, course_number, department FROM courses").fetchall()
    if not rows:
        print("\nNo courses yet.")
        return
    print("\nCourses:")
    for r in rows:
        print(f"  id={r['id']:<4} {r['course_number']:<10} {r['name']:<30} {r['department']}")


def list_class_listings():
    from shared.database import get_db
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, course_id, instructor_id, semester, schedule, capacity, enrolled_count FROM class_listings"
        ).fetchall()
    if not rows:
        print("\nNo class listings yet.")
        return
    print("\nClass Listings:")
    for r in rows:
        print(f"  id={r['id']:<4} course_id={r['course_id']:<4} instructor_id={r['instructor_id']:<4} "
              f"{r['semester']:<10} {r['schedule']:<20} {r['enrolled_count']}/{r['capacity']}")


def list_enrolments():
    from shared.database import get_db
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, student_id, class_listing_id, status, waitlist_position FROM enrolments"
        ).fetchall()
    if not rows:
        print("\nNo enrolments yet.")
        return
    print("\nEnrolments:")
    for r in rows:
        wl = f" (waitlist #{r['waitlist_position']})" if r["waitlist_position"] else ""
        print(f"  id={r['id']:<4} student_id={r['student_id']:<4} class_listing_id={r['class_listing_id']:<4} "
              f"{r['status']}{wl}")


def reset_database():
    import os
    from shared.database import DB_PATH
    confirm = prompt("Type 'yes' to confirm wiping the database", "no")
    if confirm.lower() != "yes":
        print("Cancelled.")
        return
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()
    print("Database reset. All tables empty.")


MENU = {
    "1": ("Create user", create_user),
    "2": ("Create course", create_course),
    "3": ("Create class listing", create_class_listing),
    "4": ("Create program", create_program),
    "5": ("Enrol a student", enrol_student),
    "6": ("Drop an enrolment", drop_enrolment),
    "7": ("Admin override enrol", override_enrol),
    "8": ("Submit a grade", submit_grade),
    "9": ("Approve a grade", approve_grade),
    "10": ("List users", list_users),
    "11": ("List courses", list_courses),
    "12": ("List class listings", list_class_listings),
    "13": ("List enrolments", list_enrolments),
    "14": ("Reset database", reset_database),
    "0": ("Exit", None),
}


def main():
    init_db()
    print("=" * 50)
    print("NexusEnroll CLI — direct logic access, no HTTP")
    print("=" * 50)

    while True:
        print("\n" + "-" * 50)
        for key, (label, _) in MENU.items():
            print(f"  {key}. {label}")
        choice = input("\nChoice: ").strip()

        if choice == "0":
            print("Bye.")
            break

        action = MENU.get(choice)
        if action is None:
            print("Unknown option.")
            continue

        _, fn = action
        fn()


if __name__ == "__main__":
    main()
    