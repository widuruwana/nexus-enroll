"""
course/program_repository.py

Database access for the programs table.
required_course_ids is stored as a JSON-encoded TEXT column directly on
the table, matching shared/database.py. No separate join table — the
original version used a program_requirements table that does not exist
in the shared schema, and would have broken user/repository.py's
get_progress() and notification/observers.py's advisor-alert check,
both of which read required_course_ids as JSON directly.
"""

import json
from shared.database import get_db


def insert_program(data: dict) -> dict:
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO programs (name, total_credits, required_course_ids) VALUES (?, ?, ?)",
            (data["name"], data["total_credits"],
             json.dumps(data.get("required_course_ids", [])))
        )
        program_id = cursor.lastrowid

    return fetch_program(program_id)


def fetch_program(program_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM programs WHERE id = ?", (program_id,)
        ).fetchone()

    if row is None:
        return None

    program = dict(row)
    program["required_course_ids"] = json.loads(program["required_course_ids"] or "[]")
    return program


def fetch_all_programs() -> list:
    with get_db() as conn:
        rows = conn.execute("SELECT id FROM programs").fetchall()
    return [fetch_program(row["id"]) for row in rows]


def update_program(program_id: int, data: dict) -> dict:
    fields = []
    params = []

    if data.get("name") is not None:
        fields.append("name = ?")
        params.append(data["name"])
    if data.get("total_credits") is not None:
        fields.append("total_credits = ?")
        params.append(data["total_credits"])
    if data.get("required_course_ids") is not None:
        fields.append("required_course_ids = ?")
        params.append(json.dumps(data["required_course_ids"]))

    if fields:
        params.append(program_id)
        with get_db() as conn:
            conn.execute(f"UPDATE programs SET {', '.join(fields)} WHERE id = ?", params)

    return fetch_program(program_id)
    
