"""
shared/database.py

SQLite database connection and table initialisation for NexusEnroll.
All modules import get_db() to get a connection.
Each module only reads and writes its own tables.

Using SQLite's built-in support for transactions:
    with get_db() as conn:
        conn.execute(...)
        conn.execute(...)
    # transaction committed automatically on exit, rolled back on exception

This is how the all-or-nothing enrolment transaction requirement is met
without needing a distributed transaction manager.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "nexusenroll.db"


def get_db() -> sqlite3.Connection:
    """
    Returns a SQLite connection to the database.
    Sets row_factory so rows are returned as dicts rather than tuples,
    making it easier to build response objects in repository.py files.

    Usage:
        with get_db() as conn:
            rows = conn.execute("SELECT * FROM users").fetchall()
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """
    Creates all database tables if they do not already exist.
    Called once on application startup from backend/main.py.
    Each module owns its own tables — no module reads or writes another's tables directly.

    NOTE: this is CREATE TABLE IF NOT EXISTS throughout. SQLite does not
    retroactively apply schema changes (new columns, new constraints) to
    a table that already exists on disk. If you change any table
    definition below, delete nexusenroll.db and let this function
    recreate it, or the change will silently not take effect.
    """
    with get_db() as conn:

        # ----------------------------------------------------------------
        # user module tables
        # ----------------------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT    NOT NULL,
                email       TEXT    NOT NULL UNIQUE,
                role        TEXT    NOT NULL CHECK(role IN ('student', 'faculty', 'admin')),
                is_active   INTEGER NOT NULL DEFAULT 1
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                user_id             INTEGER PRIMARY KEY REFERENCES users(id),
                program_id          INTEGER REFERENCES programs(id),
                advisor_id          INTEGER REFERENCES users(id),
                completed_courses   TEXT    NOT NULL DEFAULT '[]'
            )
        """)
        # completed_courses stored as JSON string: [{"course_id": 1, "grade": "A"}, ...]

        conn.execute("""
            CREATE TABLE IF NOT EXISTS faculty (
                user_id     INTEGER PRIMARY KEY REFERENCES users(id),
                department  TEXT    NOT NULL DEFAULT ''
            )
        """)

        # ----------------------------------------------------------------
        # course module tables
        # ----------------------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                name            TEXT    NOT NULL,
                course_number   TEXT    NOT NULL UNIQUE,
                department      TEXT    NOT NULL,
                description     TEXT    NOT NULL DEFAULT '',
                credits         INTEGER NOT NULL,
                prerequisite_ids TEXT   NOT NULL DEFAULT '[]'
            )
        """)
        # prerequisite_ids stored as JSON string: [1, 2, 3]

        conn.execute("""
            CREATE TABLE IF NOT EXISTS class_listings (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id       INTEGER NOT NULL REFERENCES courses(id),
                instructor_id   INTEGER NOT NULL REFERENCES users(id),
                semester        TEXT    NOT NULL,
                schedule        TEXT    NOT NULL,
                room            TEXT    NOT NULL,
                capacity        INTEGER NOT NULL,
                enrolled_count  INTEGER NOT NULL DEFAULT 0,
                UNIQUE(course_id, instructor_id, semester, schedule, room)
            )
        """)
        # UNIQUE constraint prevents the exact same instructor teaching the
        # exact same course at the exact same time in the exact same room
        # from being submitted as two separate listings. Added after manual
        # testing showed duplicate submissions silently created two rows.

        conn.execute("""
            CREATE TABLE IF NOT EXISTS programs (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                name                TEXT    NOT NULL,
                total_credits       INTEGER NOT NULL,
                required_course_ids TEXT    NOT NULL DEFAULT '[]'
            )
        """)
        # required_course_ids stored as JSON string: [1, 2, 3]

        conn.execute("""
            CREATE TABLE IF NOT EXISTS course_change_requests (
                id                INTEGER PRIMARY KEY AUTOINCREMENT,
                faculty_id        INTEGER NOT NULL REFERENCES users(id),
                class_listing_id  INTEGER NOT NULL REFERENCES class_listings(id),
                change_type       TEXT    NOT NULL CHECK(change_type IN ('description', 'prerequisites', 'capacity')),
                details           TEXT    NOT NULL,
                status            TEXT    NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
                created_at        TEXT    NOT NULL,
                approved_at       TEXT
            )
        """)

        # ----------------------------------------------------------------
        # enrolment module tables
        # ----------------------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS enrolments (
                id                INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id        INTEGER NOT NULL REFERENCES users(id),
                class_listing_id  INTEGER NOT NULL REFERENCES class_listings(id),
                status            TEXT    NOT NULL CHECK(status IN ('enrolled', 'waitlisted', 'dropped')),
                waitlist_position INTEGER,
                timestamp         TEXT    NOT NULL
            )
        """)

        # ----------------------------------------------------------------
        # grading module tables
        # ----------------------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS grades (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                enrolment_id  INTEGER NOT NULL REFERENCES enrolments(id),
                value         TEXT    NOT NULL,
                state         TEXT    NOT NULL DEFAULT 'Pending' CHECK(state IN ('Pending', 'Submitted')),
                submitted_at  TEXT    NOT NULL,
                approved_at   TEXT
            )
        """)

        # ----------------------------------------------------------------
        # notification module tables
        # ----------------------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL REFERENCES users(id),
                message     TEXT    NOT NULL,
                created_at  TEXT    NOT NULL,
                read        INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.commit()
        