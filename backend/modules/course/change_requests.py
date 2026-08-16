from abc import ABC, abstractmethod
from datetime import datetime
from shared.exceptions import InvalidStateTransitionError

class ChangeRequestState(ABC):
    @abstractmethod
    def approve(self, request) -> None:
        raise NotImplementedError()

class PendingRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        request.status = "Approved"
        request.approved_at = datetime.now()

class approvedRequestState(ChangeRequestState):
    def approve(self, request) -> None:
        raise InvalidStateTransitionError("CourseCHangeRequest", "Approved", "approve")

class CourseChangeRequest:
    def __init__(self, request_id: int, status: str, approved_at = None, **kwargs):
        self.request_id = request_id
        self.status = status
        self.approved_at = approved_at
        self.state = approvedRequestState() if status == "Approved" else PendingRequestState()

    def approve(self) -> None:
        self.state.approve(self)
        self.state = approvedRequestState()