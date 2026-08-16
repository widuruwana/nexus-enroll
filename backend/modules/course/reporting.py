"""
course/reporting.py

Report generation for the course module.
Read-only — no writes. All four functions were logically correct in the
original version; the only fix here is using `with get_db() as conn`
consistently, matching every other module, instead of manually opening
a connection that is never closed.
"""

from shared.database import get_db


def enrolment_report(department=None, semester=None) -> list:
    query = """
        SELECT c.department, cl.semester,
               COUNT(cl.id) as total_class_listings,
               SUM(cl.enrolled_count) as total_enrolments,
               AVG(CAST(cl.enrolled_count AS FLOAT) / cl.capacity) as average_fill_rate
        FROM class_listings cl
        JOIN courses c ON cl.course_id = c.id
        WHERE 1=1
    """
    params = []
    if department:
        query += " AND c.department = ?"
        params.append(department)
    if semester:
        query += " AND cl.semester = ?"
        params.append(semester)
    query += " GROUP BY c.department, cl.semester"

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def workload_report(semester=None) -> list:
    query = """
        SELECT cl.instructor_id, u.name as faculty_name,
               COUNT(cl.id) as class_listings_count,
               SUM(cl.enrolled_count) as total_students,
               cl.semester
        FROM class_listings cl
        JOIN users u ON cl.instructor_id = u.id
    """
    params = []
    if semester:
        query += " WHERE cl.semester = ?"
        params.append(semester)
    query += " GROUP BY cl.instructor_id, cl.semester"

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def popularity_report() -> list:
    query = """
        SELECT c.id as course_id, c.name as course_name,
               SUM(cl.enrolled_count) as total_enrolments_all_time,
               AVG(CAST(cl.enrolled_count AS FLOAT) / cl.capacity) as average_fill_rate
        FROM courses c
        LEFT JOIN class_listings cl ON c.id = cl.course_id
        GROUP BY c.id, c.name
    """
    with get_db() as conn:
        rows = conn.execute(query).fetchall()
    return [dict(row) for row in rows]


def capacity_report(threshold: float, department: str = None) -> list:
    query = """
        SELECT cl.id as class_listing_id, c.name as course_name, c.department,
               u.name as instructor_name, cl.semester, cl.capacity,
               cl.enrolled_count, (CAST(cl.enrolled_count AS FLOAT) / cl.capacity) as fill_rate
        FROM class_listings cl
        JOIN courses c ON cl.course_id = c.id
        JOIN users u ON cl.instructor_id = u.id
        WHERE (CAST(cl.enrolled_count AS FLOAT) / cl.capacity) > ?
    """
    params = [threshold]
    if department:
        query += " AND c.department = ?"
        params.append(department)

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]
    
