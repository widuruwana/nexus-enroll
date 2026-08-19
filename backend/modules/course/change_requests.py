"""
course/change_requests.py

State pattern for course change request approval/rejection.
Models the lifecycle: Pending -> Approved | Rejected (both terminal).
"""

from abc import ABC, abstractmethod
from datetime import datetime
from shared.exceptions import InvalidStateTransitionError


class ChangeRequestState(ABC):
    @abstractmethod
    def approve(self, request) -> None:
        pass

    @abstractmethod
    def reject(self, request) -> None:
        pass


class PendingRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        request.status = "Approved"
        request.approved_at = datetime.now().isoformat()

    def reject(self, request) -> None:
        request.status = "Rejected"
        request.approved_at = datetime.now().isoformat()


class ApprovedRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        raise InvalidStateTransitionError("CourseChangeRequest", "Approved", "approve")

    def reject(self, request) -> None:
        raise InvalidStateTransitionError("CourseChangeRequest", "Approved", "reject")


class RejectedRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        raise InvalidStateTransitionError("CourseChangeRequest", "Rejected", "approve")

    def reject(self, request) -> None:
        raise InvalidStateTransitionError("CourseChangeRequest", "Rejected", "reject")


class CourseChangeRequest:
    """
    Wraps a course_change_requests row and delegates approve()/reject() to
    the correct state object. Approved and Rejected are both terminal -
    neither can transition to the other or back to Pending.
    """

    def __init__(self, id: int, status: str, approved_at=None, **kwargs):
        self.id = id
        self.status = status
        self.approved_at = approved_at
        if status == "Approved":
            self.state = ApprovedRequestState()
        elif status == "Rejected":
            self.state = RejectedRequestState()
        else:
            self.state = PendingRequestState()

    def approve(self) -> None:
        self.state.approve(self)
        self.state = ApprovedRequestState()

    def reject(self) -> None:
        self.state.reject(self)
        self.state = RejectedRequestState()
