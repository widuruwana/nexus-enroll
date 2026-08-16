"""
backend/modules/notification/tests/test_notification.py

Unit tests for the notification module (Observer pattern).
Cross-module dependencies (course, user) and the database are stubbed.
Run with:
    pytest backend/modules/notification/tests/test_notification.py -v
"""

import pytest
from unittest.mock import patch, MagicMock


class TestHandleEnrolmentDropped:

    def test_notifies_promoted_student(self):
        from modules.notification.observers import handle_enrolment_dropped

        payload = {
            "student_id": 1,
            "course_id": 2,
            "class_listing_id": 5,
            "promoted_student_id": 99
        }

        with patch("modules.notification.observers._create_notification") as mock_create, \
             patch("modules.notification.observers._get_student_basic", return_value=None):
            handle_enrolment_dropped(payload)
            # Promoted student must receive a notification
            mock_create.assert_any_call(
                99,
                "A spot has opened up in a class you were waitlisted for. You have been enrolled."
            )

    def test_notifies_advisor_when_required_course_dropped(self):
        from modules.notification.observers import handle_enrolment_dropped

        payload = {
            "student_id": 1,
            "course_id": 2,
            "class_listing_id": 5,
            "promoted_student_id": None
        }

        with patch("modules.notification.observers._create_notification") as mock_create, \
             patch("modules.notification.observers._get_student_basic",
                   return_value={"program_id": 3}), \
             patch("modules.course.logic.get_program_required_course_ids",
                   return_value=[2, 4, 6], create=True), \
             patch("modules.user.logic.get_student_advisor",
                   return_value=50, create=True):
            handle_enrolment_dropped(payload)
            mock_create.assert_called_once_with(
                50,
                "Your advisee (student ID 1) has dropped a required course."
            )

    def test_no_advisor_alert_when_course_not_required(self):
        from modules.notification.observers import handle_enrolment_dropped

        payload = {
            "student_id": 1,
            "course_id": 999,  # not in required list
            "class_listing_id": 5,
            "promoted_student_id": None
        }

        with patch("modules.notification.observers._create_notification") as mock_create, \
             patch("modules.notification.observers._get_student_basic",
                   return_value={"program_id": 3}), \
             patch("modules.course.logic.get_program_required_course_ids",
                   return_value=[2, 4, 6], create=True):
            handle_enrolment_dropped(payload)
            mock_create.assert_not_called()

    def test_no_alerts_when_no_promotion_and_no_program(self):
        from modules.notification.observers import handle_enrolment_dropped

        payload = {
            "student_id": 1,
            "course_id": 2,
            "class_listing_id": 5,
            "promoted_student_id": None
        }

        with patch("modules.notification.observers._create_notification") as mock_create, \
             patch("modules.notification.observers._get_student_basic", return_value=None):
            handle_enrolment_dropped(payload)
            mock_create.assert_not_called()


class TestHandleSystemError:

    def test_notifies_all_admins(self):
        from modules.notification.observers import handle_system_error

        payload = {"module": "enrolment", "message": "Something broke", "timestamp": "2026-08-16T09:00:00"}

        with patch("modules.notification.observers._notify_all_admins") as mock_notify:
            handle_system_error(payload)
            mock_notify.assert_called_once()
            assert "enrolment" in mock_notify.call_args[0][0]


class TestHandleNoOpEvents:

    def test_enrolment_confirmed_is_noop(self):
        from modules.notification.observers import handle_enrolment_confirmed
        # Should not raise, should not call any notification creation
        handle_enrolment_confirmed({"enrolment_id": 1, "student_id": 1, "class_listing_id": 1})

    def test_grade_approved_is_noop(self):
        from modules.notification.observers import handle_grade_approved
        # mark_course_completed already happens in grading/logic.py before
        # this event fires — the notification module does not duplicate it.
        handle_grade_approved({"grade_id": 1, "enrolment_id": 1, "student_id": 1,
                               "course_id": 1, "grade_value": "A"})


class TestNotifyAllAdmins:

    def test_creates_notification_for_each_active_admin(self):
        from modules.notification.observers import _notify_all_admins

        mock_conn = MagicMock()
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)
        mock_conn.execute.return_value.fetchall.return_value = [
            {"id": 1}, {"id": 2}
        ]

        with patch("modules.notification.observers.get_db", return_value=mock_conn):
            _notify_all_admins("Test error message")
            # One INSERT per admin plus one SELECT = 3 execute calls total
            assert mock_conn.execute.call_count == 3


class TestGetNotifications:

    def test_fetch_notifications_returns_list(self):
        from modules.notification.repository import fetch_notifications

        mock_conn = MagicMock()
        mock_conn.__enter__ = MagicMock(return_value=mock_conn)
        mock_conn.__exit__ = MagicMock(return_value=False)
        mock_conn.execute.return_value.fetchall.return_value = [
            {"id": 1, "message": "Test", "created_at": "2026-08-16T09:00:00", "read": 0}
        ]

        with patch("modules.notification.repository.get_db", return_value=mock_conn):
            result = fetch_notifications(1)
            assert len(result) == 1
            assert result[0]["message"] == "Test"
            
