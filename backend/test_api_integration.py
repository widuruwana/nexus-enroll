"""
backend/test_api_integration.py

Integration tests using FastAPI's TestClient. These send real HTTP
requests through the actual mounted app (main.py) — real routers, real
status codes, real response shapes — the layer that unit tests never
touch since they call logic.py functions directly.

This is the layer where every bug found through manual UI testing
actually lived: the /student/schedule response shape mismatch, the
missing admin_id derivation, the missing role checks, the missing
threshold parameter on the capacity report. A test like
test_schedule_response_is_wrapped_object below would have caught the
shape bug the moment it was introduced, automatically, in CI.

Run with:
    cd backend
    pytest test_api_integration.py -v
"""

import pytest
from fastapi.testclient import TestClient
from shared.database import init_db, get_db


@pytest.fixture(autouse=True)
def fresh_db():
    init_db()
    yield
    with get_db() as conn:
        conn.execute("DELETE FROM notifications")
        conn.execute("DELETE FROM grades")
        conn.execute("DELETE FROM course_change_requests")
        conn.execute("DELETE FROM enrolments")
        conn.execute("DELETE FROM class_listings")
        conn.execute("DELETE FROM courses")
        conn.execute("DELETE FROM programs")
        conn.execute("DELETE FROM students")
        conn.execute("DELETE FROM faculty")
        conn.execute("DELETE FROM users")
        conn.commit()


@pytest.fixture
def client():
    from main import app
    return TestClient(app)


def headers(user_id, role):
    return {"X-User-ID": str(user_id), "X-User-Role": role}


@pytest.fixture
def seeded(client):
    """
    Creates one admin, one faculty, one student, one course, and one
    class listing with capacity=1 so waitlist behaviour is easy to
    trigger. Returns all the ids tests need.
    """
    admin = client.post("/users", json={
        "name": "Admin", "email": "admin@test.edu", "role": "admin"
    }).json()

    faculty = client.post("/users", json={
        "name": "Prof Silva", "email": "silva@test.edu", "role": "faculty"
    }).json()

    student = client.post("/users", json={
        "name": "Alice", "email": "alice@test.edu", "role": "student"
    }).json()

    course = client.post("/courses", json={
        "name": "Software Architecture", "course_number": "SCS2303",
        "department": "CS", "description": "", "credits": 3,
        "prerequisite_ids": []
    }, headers=headers(admin["id"], "admin")).json()

    listing = client.post("/class-listings", json={
        "course_id": course["id"], "instructor_id": faculty["id"],
        "semester": "S1 2026", "schedule": "Mon 9am", "room": "301",
        "capacity": 1
    }, headers=headers(admin["id"], "admin")).json()

    return {
        "admin": admin, "faculty": faculty, "student": student,
        "course": course, "listing": listing
    }


# ---------------------------------------------------------------------------
# The exact bug that started this: schedule response shape
# ---------------------------------------------------------------------------

def test_schedule_response_is_wrapped_object(client, seeded):
    """
    Regression test for the actual bug found during manual UI testing:
    GET /student/schedule previously returned a bare array. student.js
    does data.enrolments.forEach(), which is undefined on a bare array.
    This test fails loudly if that regresses.
    """
    student = seeded["student"]
    listing = seeded["listing"]

    client.post("/student/enrolments", json={"class_listing_id": listing["id"]},
                headers=headers(student["id"], "student"))

    res = client.get("/student/schedule", headers=headers(student["id"], "student"))
    assert res.status_code == 200
    body = res.json()

    assert isinstance(body, dict), "Response must be an object, not a bare array"
    assert "enrolments" in body
    assert isinstance(body["enrolments"], list)
    assert len(body["enrolments"]) == 1
    assert body["enrolments"][0]["course_number"] == "SCS2303"


# ---------------------------------------------------------------------------
# Student flow
# ---------------------------------------------------------------------------

def test_student_enrol_success(client, seeded):
    res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                       headers=headers(seeded["student"]["id"], "student"))
    assert res.status_code == 201
    assert res.json()["status"] == "enrolled"


def test_student_cannot_enrol_as_another_student(client, seeded):
    """
    Regression test: student_id was previously trusted from the request
    body, letting any caller enrol as any student. student_id now comes
    only from X-User-ID, so this confirms a nonexistent header identity
    fails as a real lookup failure rather than silently succeeding.
    """
    res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                       headers=headers(999999, "student"))
    assert res.status_code in (400, 404)


def test_student_enrol_full_class_waitlists(client, seeded):
    client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                headers=headers(seeded["student"]["id"], "student"))

    bob = client.post("/users", json={
        "name": "Bob", "email": "bob@test.edu", "role": "student"
    }).json()

    res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                       headers=headers(bob["id"], "student"))
    assert res.status_code == 201
    assert res.json()["status"] == "waitlisted"


def test_student_drop_own_enrolment(client, seeded):
    enrol_res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                             headers=headers(seeded["student"]["id"], "student"))
    enrolment_id = enrol_res.json()["id"]

    res = client.delete(f"/student/enrolments/{enrolment_id}",
                         headers=headers(seeded["student"]["id"], "student"))
    assert res.status_code == 200


def test_student_cannot_drop_someone_elses_enrolment(client, seeded):
    """Regression test for the ownership check added after manual testing."""
    enrol_res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                             headers=headers(seeded["student"]["id"], "student"))
    enrolment_id = enrol_res.json()["id"]

    other_student = client.post("/users", json={
        "name": "Charlie", "email": "charlie@test.edu", "role": "student"
    }).json()

    res = client.delete(f"/student/enrolments/{enrolment_id}",
                         headers=headers(other_student["id"], "student"))
    assert res.status_code == 403


# ---------------------------------------------------------------------------
# Faculty flow
# ---------------------------------------------------------------------------

def test_faculty_load_roster(client, seeded):
    client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                headers=headers(seeded["student"]["id"], "student"))

    res = client.get(f"/faculty/roster/{seeded['listing']['id']}",
                      headers=headers(seeded["faculty"]["id"], "faculty"))
    assert res.status_code == 200
    assert len(res.json()["students"]) == 1


def test_faculty_submit_grade(client, seeded):
    enrol_res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                             headers=headers(seeded["student"]["id"], "student"))
    enrolment_id = enrol_res.json()["id"]

    res = client.post("/faculty/grades",
                       json={"enrolment_id": enrolment_id, "value": "A"},
                       headers=headers(seeded["faculty"]["id"], "faculty"))
    assert res.status_code == 201
    assert res.json()["state"] == "Pending"


def test_faculty_batch_grades_partial_success(client, seeded):
    """
    Regression test for the batch grading crash: previously the router
    passed raw dicts instead of Pydantic objects with real attributes,
    raising AttributeError on the first grade. This confirms the fix:
    the endpoint accepts real JSON and handles one bad entry gracefully.
    """
    enrol_res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                             headers=headers(seeded["student"]["id"], "student"))
    enrolment_id = enrol_res.json()["id"]

    res = client.post("/faculty/grades/batch", json={
        "class_listing_id": seeded["listing"]["id"],
        "grades": [
            {"enrolment_id": enrolment_id, "value": "A"},
            {"enrolment_id": 999999, "value": "INVALID"}
        ]
    }, headers=headers(seeded["faculty"]["id"], "faculty"))

    assert res.status_code == 200
    body = res.json()
    assert len(body["saved"]) == 1
    assert len(body["errors"]) == 1


def test_faculty_submit_change_request(client, seeded):
    """
    Regression test: previously this crashed with TypeError since the
    facade signature only accepted 2 of the 4 required parameters.
    """
    res = client.post("/faculty/change-requests", json={
        "class_listing_id": seeded["listing"]["id"],
        "change_type": "capacity",
        "details": "Please increase to 40"
    }, headers=headers(seeded["faculty"]["id"], "faculty"))
    assert res.status_code == 201
    assert res.json()["status"] == "Pending"


# ---------------------------------------------------------------------------
# Admin flow
# ---------------------------------------------------------------------------

def test_admin_endpoints_reject_non_admin(client, seeded):
    """Every write/report endpoint under /admin must reject a non-admin caller."""
    res = client.post("/admin/courses", json={
        "name": "X", "course_number": "X101", "department": "CS",
        "description": "", "credits": 3, "prerequisite_ids": []
    }, headers=headers(seeded["student"]["id"], "student"))
    assert res.status_code == 403


def test_admin_create_course_duplicate_conflict(client, seeded):
    """
    Regression test: duplicate course_number previously crashed with a
    raw unhandled 500 instead of a clean 409, and a NOT NULL violation
    on a different field used to be mislabeled as this exact conflict.
    """
    data = {
        "name": "Duplicate Course", "course_number": "DUP101",
        "department": "CS", "description": "test", "credits": 3,
        "prerequisite_ids": []
    }
    first = client.post("/admin/courses", json=data,
                         headers=headers(seeded["admin"]["id"], "admin"))
    assert first.status_code == 201

    second = client.post("/admin/courses", json=data,
                          headers=headers(seeded["admin"]["id"], "admin"))
    assert second.status_code == 409


def test_admin_enrol_override_derives_admin_id_from_header(client, seeded):
    """
    Regression test: previously required admin_id in the request body
    and crashed with TypeError since the facade never accepted or
    forwarded it. Confirms the endpoint works using only student_id and
    class_listing_id in the body, with admin_id coming from the header.
    """
    res = client.post("/admin/enrolments/override", json={
        "student_id": seeded["student"]["id"],
        "class_listing_id": seeded["listing"]["id"]
    }, headers=headers(seeded["admin"]["id"], "admin"))
    assert res.status_code == 201
    assert res.json()["override"] is True


def test_admin_approve_and_reject_change_request_cycle(client, seeded):
    submit = client.post("/faculty/change-requests", json={
        "class_listing_id": seeded["listing"]["id"],
        "change_type": "capacity", "details": "test"
    }, headers=headers(seeded["faculty"]["id"], "faculty"))
    request_id = submit.json()["id"]

    approve = client.put(f"/admin/change-requests/{request_id}/approve",
                          headers=headers(seeded["admin"]["id"], "admin"))
    assert approve.status_code == 200
    assert approve.json()["status"] == "Approved"

    # Approved is terminal — rejecting an already-approved request must fail
    reject = client.put(f"/admin/change-requests/{request_id}/reject",
                         headers=headers(seeded["admin"]["id"], "admin"))
    assert reject.status_code == 400


def test_admin_reports_all_four_respond_correctly(client, seeded):
    """
    Regression test: all four report facade functions previously crashed
    — three via TypeError/SQL binding errors from a mismatched filters
    dict, and capacity specifically had no way to even supply a
    threshold. Confirms all four now return 200 with the right shape.
    """
    a = headers(seeded["admin"]["id"], "admin")

    r1 = client.get("/admin/reports/enrolment", headers=a)
    assert r1.status_code == 200
    assert isinstance(r1.json(), list)

    r2 = client.get("/admin/reports/workload", headers=a)
    assert r2.status_code == 200
    assert isinstance(r2.json(), list)

    r3 = client.get("/admin/reports/popularity", headers=a)
    assert r3.status_code == 200
    assert isinstance(r3.json(), list)

    r4 = client.get("/admin/reports/capacity", params={"threshold": 0.5}, headers=a)
    assert r4.status_code == 200
    assert isinstance(r4.json(), list)

    # threshold is required — omitting it must fail, not silently default
    r5 = client.get("/admin/reports/capacity", headers=a)
    assert r5.status_code == 422


def test_admin_pending_grades_and_change_requests_lists(client, seeded):
    enrol_res = client.post("/student/enrolments", json={"class_listing_id": seeded["listing"]["id"]},
                             headers=headers(seeded["student"]["id"], "student"))
    client.post("/faculty/grades", json={"enrolment_id": enrol_res.json()["id"], "value": "A"},
                headers=headers(seeded["faculty"]["id"], "faculty"))
    client.post("/faculty/change-requests", json={
        "class_listing_id": seeded["listing"]["id"], "change_type": "capacity", "details": "test"
    }, headers=headers(seeded["faculty"]["id"], "faculty"))

    a = headers(seeded["admin"]["id"], "admin")

    grades_res = client.get("/admin/grades/pending", headers=a)
    assert grades_res.status_code == 200
    assert len(grades_res.json()) == 1

    requests_res = client.get("/admin/change-requests/pending", headers=a)
    assert requests_res.status_code == 200
    assert len(requests_res.json()) == 1