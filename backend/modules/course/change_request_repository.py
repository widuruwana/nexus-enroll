from shared.database import get_db

def insert_change_request(data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO course_change_requests (faculty_id, class_listing_id, change_type, details, status) VALUES (?, ?, ?, ?, 'Pending')",
        (data["faculty_id"], data["class_listing_id"], data["change_type"], data["details"])
    )
    req_id = cursor.lastrowid
    db.commit()
    return fetch_change_request(req_id)

def fetch_change_request(request_id: int) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM course_change_requests WHERE id = ?", (request_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

def update_change_request_status(request_id: int, status: str, approved_at) -> None:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE course_change_requests SET status = ?, approved_at = ? WHERE id = ?", (status, approved_at, request_id))
    db.commit()