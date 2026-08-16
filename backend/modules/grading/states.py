from abc import ABC, abstractmethod
from shared.exceptions import InvalidStateTransitionError # Assumed from shared exceptions

class GradeState(ABC):
    @abstractmethod
    def approve(self, grade) -> None:
        raise NotImplementedError()

class PendingState(GradeState):
    def approve(self, grade) -> None:
        grade["state"] = "Submitted" # Assuming grade is represented as a dictionary locally

class SubmittedState(GradeState):
    def approve(self, grade) -> None:
        raise InvalidStateTransitionError("Grade", "Submitted", "approve")