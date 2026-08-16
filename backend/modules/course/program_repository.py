from shared.database import get_db

def insert_program(data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO programs (name, total_credits) VALUES (?, ?)", (data["name"], data["total_credits"]))
    prog_id = cursor.lastrowid
    for cid in data.get("required_course_ids", []):
        cursor.execute("INSERT INTO program_requirements (program_id, course_id) VALUES (?, ?)", (prog_id, cid))
    db.commit()
    return fetch_program(prog_id)

def fetch_program(program_id: int) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM programs WHERE id = ?", (program_id,))
    row = cursor.fetchone()
    if not row:
        return None
    prog = dict(row)
    cursor.execute("SELECT course_id FROM program_requirements WHERE program_id = ?", (program_id,))
    prog["required_course_ids"] = [r["course_id"] for r in cursor.fetchall()]
    return prog

def fetch_all_programs() -> list:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id FROM programs")
    return [fetch_program(row["id"]) for row in cursor.fetchall()]

def update_program(program_id: int, data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    if "name" in data or "total_credits" in data:
        fields, params = [], []
        if data.get("name"):
            fields.append("name = ?")
            params.append(data["name"])
        if data.get("total_credits") is not None:
            fields.append("total_credits = ?")
            params.append(data["total_credits"])
        params.append(program_id)
        cursor.execute(f"UPDATE programs SET {', '.join(fields)} WHERE id = ?", params)
    if "required_course_ids" in data and data["required_course_ids"] is not None:
        cursor.execute("DELETE FROM program_requirements WHERE program_id = ?", (program_id,))
        for cid in data["required_course_ids"]:
            cursor.execute("INSERT INTO program_requirements (program_id, course_id) VALUES (?, ?)", (program_id, cid))
    db.commit()
    return fetch_program(program_id)