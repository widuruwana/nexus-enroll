import os
from shared.database import DB_PATH, get_db

print("DB file exists:", os.path.exists(DB_PATH))
print("DB path:", DB_PATH)

with get_db() as conn:
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    print("Tables:", [t[0] for t in tables])

    print("\n--- Users ---")
    users = conn.execute("SELECT id, name, email, role FROM users").fetchall()
    for u in users:
        print(dict(u))

    print("\n--- Courses ---")
    courses = conn.execute("SELECT id, name, course_number, department FROM courses").fetchall()
    for c in courses:
        print(dict(c))

    print("\n--- Class Listings ---")
    listings = conn.execute(
        "SELECT id, course_id, instructor_id, semester, capacity, enrolled_count FROM class_listings"
    ).fetchall()
    for l in listings:
        print(dict(l))

    print("\n--- Enrolments ---")
    enrolments = conn.execute(
        "SELECT id, student_id, class_listing_id, status, waitlist_position FROM enrolments"
    ).fetchall()
    for e in enrolments:
        print(dict(e))
        