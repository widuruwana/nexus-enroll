"""
backend/test_imports.py

Smoke test: every router must import cleanly.

None of the existing tests (test_enrolment.py, test_grading.py,
test_notification.py, test_course.py, test_user.py) ever import
modules.student, modules.faculty, or modules.admin — so a broken import
anywhere in the facade layer (a function that doesn't exist, a typo in
an import name, a circular import) can pass the full test suite while
the actual application fails to start.

This test exists specifically to catch that. If any router fails to
import, main.py will fail to start the same way, since main.py imports
every router at module load time.

Run with:
    cd backend
    pytest test_imports.py -v
"""


def test_user_router_imports():
    from modules.user.router import router
    assert router is not None


def test_course_router_imports():
    from modules.course.router import router
    assert router is not None


def test_enrolment_router_imports():
    from modules.enrolment.router import router
    assert router is not None


def test_grading_router_imports():
    from modules.grading.router import router
    assert router is not None


def test_notification_router_imports():
    from modules.notification.router import router
    assert router is not None


def test_student_router_imports():
    from modules.student.router import router
    assert router is not None


def test_faculty_router_imports():
    from modules.faculty.router import router
    assert router is not None


def test_admin_router_imports():
    from modules.admin.router import router
    assert router is not None


def test_notification_observers_import_and_register():
    """
    observers.py registers its event handlers as a side effect of being
    imported (subscribe() calls at module level). Confirms this import
    itself does not fail, which would silently disable every
    Observer-pattern notification in the system without any other test
    catching it.
    """
    import modules.notification.observers  # noqa: F401


def test_main_app_imports_and_builds():
    """
    The real end-to-end check: this is the exact same import sequence
    backend/main.py runs on startup. If this test passes, the app can
    actually start. If it fails, uvicorn would fail to start too.
    """
    from backend.main import app
    assert app is not None