"""
scripts/demo_scenarios.py

Required by the assignment brief: "a simple main function or test classes
that simulate student, faculty and administration functions/user stories."

This script calls the real logic layer of every module directly — no
mocking, no stubs. It exercises the four cross-module flows documented
in the project plan (Section 6) end to end, against real merged code:

  Flow 1: Grade approval triggers completed_courses update
  Flow 2: Drop triggers waitlist promotion
  Flow 3: Drop triggers advisor alert
  Flow 4: Admin override bypasses validation, does not trigger promotion

Each step prints what is happening (suitable for narrating during the
screencast) and asserts the expected outcome, so this script also acts
as an integration test — if any two modules' contracts drift apart,
this script fails loudly instead of silently.

Run with:
    python scripts/demo_scenarios.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from shared.database import init_db, DB_PATH
from shared.exceptions import ValidationError, ConflictError, InvalidStateTransitionError

# Import observers FIRST so event handlers are registered before any
# enrol/drop/approve call publishes an event. Mirrors backend/main.py.
import modules.notification.observers  # noqa: F401

from modules.user import logic as user_logic
from modules.course import logic as course_logic
from modules.course import reporting as course_reporting
from modules.enrolment import logic as enrolment_logic
from modules.grading import logic as grading_logic
from modules.grading.models import GradeSubmit
from modules.notification import repository as notification_repository


def section(title: str):
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


def step(msg: str):
    print(f"\n>> {msg}")


def main():
    # Fresh database for every demo run so it is fully reproducible.
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()

    section("SETUP: Creating accounts, courses, and program")

    step("Creating instructor account (Prof. Silva)")
    instructor = user_logic.create_user({
        "name": "Prof. Silva", "email": "silva@nexus.edu", "role": "faculty"
    })
    print(f"   Created: {instructor['name']} (id={instructor['id']})")

    step("Creating admin account")
    admin = user_logic.create_user({
        "name": "Admin User", "email": "admin@nexus.edu", "role": "admin"
    })
    print(f"   Created: {admin['name']} (id={admin['id']})")

    step("Creating prerequisite course: CS101 Intro to Programming")
    cs101 = course_logic.create_course({
        "name": "Intro to Programming", "course_number": "CS101",
        "department": "CS", "description": "Programming fundamentals",
        "credits": 3, "prerequisite_ids": []
    })

    step("Creating main course: SCS2303 Software Architecture (requires CS101)")
    scs2303 = course_logic.create_course({
        "name": "Software Architecture", "course_number": "SCS2303",
        "department": "CS", "description": "Design patterns and architecture",
        "credits": 3, "prerequisite_ids": [cs101["id"]]
    })

    step("Creating a ClassListing for SCS2303 with capacity=1 (to demo waitlisting quickly)")
    listing = course_logic.create_class_listing({
        "course_id": scs2303["id"], "instructor_id": instructor["id"],
        "semester": "S1 2026", "schedule": "Mon/Wed 9:00-10:30",
        "room": "301", "capacity": 1
    })
    print(f"   ClassListing id={listing['id']}, capacity={listing['capacity']}")

    step("Creating a degree program requiring both courses")
    program = course_logic.create_program({
        "name": "BSc Computer Science", "total_credits": 6,
        "required_course_ids": [cs101["id"], scs2303["id"]]
    })

    step("Creating students: Alice (completed CS101), Bob, Charlie (no prerequisites)")
    alice = user_logic.create_user({
        "name": "Alice", "email": "alice@nexus.edu", "role": "student",
        "program_id": program["id"], "advisor_id": instructor["id"]
    })
    bob = user_logic.create_user({
        "name": "Bob", "email": "bob@nexus.edu", "role": "student",
        "program_id": program["id"]
    })
    charlie = user_logic.create_user({
        "name": "Charlie", "email": "charlie@nexus.edu", "role": "student",
        "program_id": program["id"]
    })

    # Alice needs to have already completed CS101 to pass the prerequisite check.
    # Simulate this directly via mark_course_completed (as if from a prior semester).
    user_logic.mark_course_completed(alice["id"], cs101["id"], "A")

    section("STEP 1: Student browses the course catalogue")

    results = course_logic.search_courses(department="CS")
    assert len(results) == 2, f"Expected 2 CS courses, got {len(results)}"
    print(f"   Found {len(results)} courses in CS department")
    for c in results:
        print(f"   - {c['course_number']}: {c['name']}")

    section("STEP 2: Charlie tries to enrol WITHOUT completing the prerequisite")

    try:
        enrolment_logic.enrol(charlie["id"], listing["id"])
        raise AssertionError("Expected ValidationError for missing prerequisite, but enrol succeeded")
    except ValidationError as e:
        assert e.reason == "missing_prerequisites"
        print(f"   Correctly rejected: {e.message}")

    section("STEP 3: Alice enrols (has completed CS101, class has 1 seat)")

    alice_enrolment = enrolment_logic.enrol(alice["id"], listing["id"])
    assert alice_enrolment["status"] == "enrolled"
    print(f"   Alice enrolled. Enrolment id={alice_enrolment['id']}")

    section("STEP 4: Bob tries to enrol in the now-full class -> waitlisted")

    # Bob also needs CS101 to pass validation and reach the capacity check.
    user_logic.mark_course_completed(bob["id"], cs101["id"], "B")
    bob_enrolment = enrolment_logic.enrol(bob["id"], listing["id"])
    assert bob_enrolment["status"] == "waitlisted"
    assert bob_enrolment["waitlist_position"] == 1
    print(f"   Bob waitlisted at position {bob_enrolment['waitlist_position']}")

    section("STEP 5: Alice drops -> Flow 2 (waitlist promotion) + Flow 3 (advisor alert)")

    drop_result = enrolment_logic.drop(alice_enrolment["id"])
    assert drop_result["waitlist_promoted_student_id"] == bob["id"], \
        "Bob should have been promoted from the waitlist"
    print(f"   Alice dropped. Promoted student id={drop_result['waitlist_promoted_student_id']}")

    bob_notifications = notification_repository.fetch_notifications(bob["id"])
    assert len(bob_notifications) >= 1, "Bob should have received a waitlist-promotion notification"
    print(f"   Bob's notification: \"{bob_notifications[0]['message']}\"")

    advisor_notifications = notification_repository.fetch_notifications(instructor["id"])
    assert len(advisor_notifications) >= 1, \
        "Advisor should have been alerted since SCS2303 is a required course Alice dropped"
    print(f"   Advisor's notification: \"{advisor_notifications[0]['message']}\"")

    section("STEP 6: Faculty submits grades, including one invalid entry")

    bob_roster_enrolment_id = bob_enrolment["id"]

    batch_result = grading_logic.submit_batch_grades(listing["id"], [
        GradeSubmit(enrolment_id=bob_roster_enrolment_id, value="A"),
        GradeSubmit(enrolment_id=999999, value="INVALID"),
    ])
    assert len(batch_result["saved"]) == 1, "Bob's valid grade should be saved"
    assert len(batch_result["errors"]) == 1, "The invalid entry should be reported, not crash the batch"
    print(f"   Saved: {len(batch_result['saved'])}, Errors: {len(batch_result['errors'])}")
    print(f"   Bob's grade is now: {batch_result['saved'][0]['state']}")

    section("STEP 7: Admin approves Bob's grade -> Flow 1 (completed_courses update)")

    bob_grade_id = batch_result["saved"][0]["id"]
    approved_grade = grading_logic.approve_grade(bob_grade_id)
    assert approved_grade["state"] == "Submitted"
    print(f"   Grade approved. State: {approved_grade['state']}")

    bob_progress = user_logic.get_progress(bob["id"])
    completed_ids = [c["course_id"] for c in bob_progress["completed_courses"]]
    assert scs2303["id"] in completed_ids, \
        "SCS2303 should now appear in Bob's completed_courses after grade approval"
    print(f"   Bob's completed courses: {[c['course_name'] for c in bob_progress['completed_courses']]}")

    section("STEP 8: Approving the same grade again is rejected (State pattern)")

    try:
        grading_logic.approve_grade(bob_grade_id)
        raise AssertionError("Expected InvalidStateTransitionError on double-approval")
    except InvalidStateTransitionError:
        print("   Correctly rejected: grade is already Submitted")

    section("STEP 9: Faculty submits a course change request, admin approves it")

    change_request = course_logic.submit_change_request(
        instructor["id"], listing["id"], "capacity", "Please increase capacity to 40"
    )
    assert change_request["status"] == "Pending"

    approved_request = course_logic.approve_change_request(change_request["id"])
    assert approved_request["status"] == "Approved"
    print(f"   Change request approved (State pattern reused from grading)")

    section("STEP 10: Admin force-adds Charlie -> Flow 4 (override bypasses validation)")

    listing_before = course_logic.get_class_listing(listing["id"])
    override_result = enrolment_logic.enrol_override(charlie["id"], listing["id"], admin["id"])
    assert override_result["status"] == "enrolled"
    assert override_result["override"] is True

    listing_after = course_logic.get_class_listing(listing["id"])
    assert listing_after.enrolled_count == listing_before.enrolled_count + 1, \
        "Override should increment enrolled_count by exactly 1, with no waitlist side effects"
    print(f"   Charlie force-enrolled despite missing prerequisite. "
          f"enrolled_count: {listing_before.enrolled_count} -> {listing_after.enrolled_count}")

    section("STEP 11: Admin generates a capacity report")

    report = course_reporting.capacity_report(threshold=0.9)
    assert len(report) >= 1, "The over-capacity ClassListing should appear in the report"
    print(f"   ClassListings over 90% capacity: {len(report)}")
    for r in report:
        print(f"   - {r['course_name']}: {r['enrolled_count']}/{r['capacity']} "
              f"({r['fill_rate']:.0%})")

    section("ALL SCENARIOS COMPLETED SUCCESSFULLY")
    print("\nEvery assertion passed. All four cross-module flows verified against real code:")
    print("  Flow 1 (grade approval -> completed_courses)  [OK]")
    print("  Flow 2 (drop -> waitlist promotion)            [OK]")
    print("  Flow 3 (drop -> advisor alert)                 [OK]")
    print("  Flow 4 (override -> no waitlist trigger)        [OK]")


if __name__ == "__main__":
    main()
    