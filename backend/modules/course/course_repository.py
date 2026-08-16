from shared.database import get_db

def insert_course(data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO courses (name, course_number, department, description, credits) VALUES (?, ?, ?, ?, ?)",
        (data["name"], data["course_number"], data["department"], data["description"], data["credits"])
    )
    course_id = cursor.lastrowid
    for prereq_id in data.get["prerequisite_ids", []]:
        cursor.execute("INSERT INTO course_prerequisites (course_id, prerequisite_id) VALUES (?, ?)", (course_id, prereq_id))
    db.commit()
    return fetch_course(course_id)

def fetch_course(course_id: int) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM courses WHERE id = ?", (course_id))
    row = cursor.fetchone()
    if not row:
        return None
    course = dict(row)
    cursor.execute("SELECT prerequisite_id FROM course_prerequisites WHERE course_id = ?", (course_id))
    course["prerequisite_ids"] = [r["prerequisite_id"] for r in cursor.fetchall()]
    return 

def fetch_all_courses(filters: dict) -> list:
    db = get_db()
    cursor = db.cursor()
    query = "SELECT DISTINCT c.* FROM courses c LEFT JOIN class_listings cl ON c.id = cl.course_id WHERE 1=1"
    params = []

    if filters.get("department"):
        query += " AND c.department = ?"
        params.append(filters["department"])
    if filters.get("course_number"):
        query += " AND c.course_number = ?"
        params.append(filters["course_number"])
    if filters.get("keyword"):
        query += " AND (c.name LIKE ? OR c.description LIKE ?)"
        params.extend([f"%{filters['keyword']}%", f"%{filters['keyword']}%"])
    if filters.get("instructor_id"):
        query += " AND cl.instructor_id = ?"
        params.append(filters["instructor_id"])
    if filters.get("semester"):
        query += " AND cl.semester = ?"
        params.append(filters["semester"])

def update_course(course_id: int, data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    fields = []
    params = []
    for key, value in data.items():
        if key != "prerequisite_ids" and value is not None:
            fields.append(f"{key} = ?")
            params.append(value)
    if fields:
        params.append(course_id)
        cursor.execute(f"UPDATE courses SET {', '.join(fields)} WHERE id = ?", params)
    
    if "prerequisite_ids" in data and data["prerequisite_ids"] is not None:
        cursor.execute("DELETE FROM course_prerequisites WHERE course_id = ?", (course_id,))
        for prereq_id in data["prerequisite_ids"]:
            cursor.execute("INSERT INTO course_prerequisites (course_id, prerequisite_id) VALUES (?, ?)", (course_id, prereq_id))
            
    db.commit()
    return fetch_course(course_id)

def delete_course(course_id: int) -> None:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM course_prerequisites WHERE course_id = ?", (course_id,))
    cursor.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    db.commit()