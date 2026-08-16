"""
course/change_requests.py

State pattern for course change request approval.
Models the lifecycle: Pending -> Approved.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from shared.exceptions import InvalidStateTransitionError


class ChangeRequestState(ABC):
    @abstractmethod
    def approve(self, request) -> None:
        pass


class PendingRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        request.status = "Approved"
        request.approved_at = datetime.now().isoformat()


class ApprovedRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        raise InvalidStateTransitionError("CourseChangeRequest", "Approved", "approve")


class CourseChangeRequest:
    """
    Wraps a course_change_requests row and delegates approve() to the
    correct state object.

    Bug fixed during review: the constructor previously took a parameter
    named request_id, but repository.fetch_change_request() returns a dict
    with the key "id" (matching the actual database column and every other
    entity in the codebase). Passing that dict via CourseChangeRequest(**data)
    raised a TypeError since "id" never matched "request_id". Renamed to
    "id" for consistency with the rest of the codebase and the actual data.
    """

    def __init__(self, id: int, status: str, approved_at=None, **kwargs):
        self.id = id
        self.status = status
        self.approved_at = approved_at
        self.state = ApprovedRequestState() if status == "Approved" else PendingRequestState()

    def approve(self) -> None:
        self.state.approve(self)
        self.state = ApprovedRequestState()
        
