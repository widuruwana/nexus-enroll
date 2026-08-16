"""
shared/events.py

Simple publish/subscribe event bus for NexusEnroll.
Implements the Observer pattern at the system level.

Publishers (enrolment/logic.py, grading/logic.py) call publish() to fire events.
Subscribers (notification/observers.py) call subscribe() to register handlers.

This keeps publishers and subscribers fully decoupled — enrolment logic
never imports notification logic, and notification logic never imports
enrolment logic. Both depend only on this shared event bus.

Supported events:
    enrolment.dropped   — fired by enrolment/logic.py after a successful drop
    enrolment.confirmed — fired by enrolment/logic.py after a successful enrol
    grade.approved      — fired by grading/logic.py after a grade is approved
    system.error        — fired by any module when an unexpected error occurs
"""

from typing import Callable

# Internal registry: maps event name to a list of handler functions.
# Each handler takes a single dict payload as its argument.
_subscribers: dict[str, list[Callable[[dict], None]]] = {}


def subscribe(event_name: str, handler: Callable[[dict], None]) -> None:
    """
    Register a handler function to be called whenever event_name is published.
    Called once at application startup by notification/observers.py.

    Args:
        event_name: the event to listen for, e.g. "enrolment.dropped"
        handler:    a function that accepts a dict payload

    Usage:
        subscribe("enrolment.dropped", handle_drop)
    """
    if event_name not in _subscribers:
        _subscribers[event_name] = []
    _subscribers[event_name].append(handler)


def publish(event_name: str, payload: dict) -> None:
    """
    Fire an event. Calls all registered handlers for event_name in order.
    If no handlers are registered, does nothing (not an error).

    Args:
        event_name: the event being fired, e.g. "enrolment.dropped"
        payload:    a dict with event-specific data (see contracts below)

    Payload contracts by event:

    enrolment.dropped:
        {
            "enrolment_id":         int,
            "student_id":           int,
            "class_listing_id":     int,
            "course_id":            int,
            "promoted_student_id":  int | None
        }

    enrolment.confirmed:
        {
            "enrolment_id":         int,
            "student_id":           int,
            "class_listing_id":     int
        }

    grade.approved:
        {
            "grade_id":     int,
            "enrolment_id": int,
            "student_id":   int,
            "course_id":    int,
            "grade_value":  str
        }

    system.error:
        {
            "module":   str,
            "message":  str,
            "timestamp": str
        }

    Usage:
        publish("enrolment.dropped", {
            "enrolment_id": 5,
            "student_id": 1,
            "class_listing_id": 3,
            "course_id": 2,
            "promoted_student_id": 7
        })
    """
    handlers = _subscribers.get(event_name, [])
    for handler in handlers:
        handler(payload)


def clear_all() -> None:
    """
    Removes all registered subscribers.
    Only used in tests to reset state between test cases.
    Never call this in production code.
    """
    _subscribers.clear()