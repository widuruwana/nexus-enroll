from shared.database import get_db

def insert_class_listing(data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO class_listings (course_id, instructor_id, semester, schedule, room, capacity, enrolled_count) VALUES (?, ?, ?, ?, ?, ?, 0)",
        (data["course_id"], data["instructor_id"], data["semester"], data["schedule"], data["room"], data["capacity"])
    )
    listing_id = cursor.lastrowid
    db.commit()
    return fetch_class_listing(listing_id)

def fetch_class_listing(class_listing_id: int) -> dict:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM class_listings WHERE id = ?", (class_listing_id,))
    row = cursor.fetchone()
    return dict(row) if row else None

def fetch_class_listings_for_course(course_id: int) -> list:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM class_listings WHERE course_id = ?", (course_id,))
    return [dict(row) for row in cursor.fetchall()]

def update_class_listing(class_listing_id: int, data: dict) -> dict:
    db = get_db()
    cursor = db.cursor()
    fields = []
    params = []
    for key, value in data.items():
        if value is not None:
            fields.append(f"{key} = ?")
            params.append(value)
    if fields:
        params.append(class_listing_id)
        cursor.execute(f"UPDATE class_listings SET {', '.join(fields)} WHERE id = ?", params)
        db.commit()
    return fetch_class_listing(class_listing_id)

def delete_class_listing(class_listing_id: int) -> None:
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM class_listings WHERE id = ?", (class_listing_id,))
    db.commit()