"""
shared/exceptions.py

Custom exception classes for NexusEnroll.
All modules import and raise these instead of using generic Python exceptions,
so the router layer can catch them consistently and return the correct HTTP
status codes without putting error-handling logic in logic.py.
"""


class NotFoundError(Exception):
    """
    Raised when a requested resource does not exist in the database.
    Router catches this and returns HTTP 404.

    Usage:
        raise NotFoundError("User", user_id)
    """
    def __init__(self, resource: str, id: int):
        self.resource = resource
        self.id = id
        super().__init__(f"{resource} with id {id} not found.")


class ValidationError(Exception):
    """
    Raised when a business rule validation fails.
    Router catches this and returns HTTP 400.

    Usage:
        raise ValidationError("missing_prerequisites", "Student has not completed CS201.")
    """
    def __init__(self, reason: str, message: str):
        self.reason = reason
        self.message = message
        super().__init__(message)


class ConflictError(Exception):
    """
    Raised when an operation conflicts with existing state.
    Router catches this and returns HTTP 409.

    Examples:
        - Student already enrolled or waitlisted for a ClassListing
        - Email address already in use

    Usage:
        raise ConflictError("Student is already enrolled in this ClassListing.")
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class ForbiddenError(Exception):
    """
    Raised when a user attempts an action their role does not permit.
    Router catches this and returns HTTP 403.

    Usage:
        raise ForbiddenError("Only admins can override enrolment rules.")
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class InvalidStateTransitionError(Exception):
    """
    Raised by the State pattern (grading/states.py, course/change_requests.py)
    when an invalid state transition is attempted.
    Router catches this and returns HTTP 400.

    Usage:
        raise InvalidStateTransitionError("Grade", "Submitted", "approve")
    """
    def __init__(self, entity: str, current_state: str, attempted_action: str):
        self.entity = entity
        self.current_state = current_state
        self.attempted_action = attempted_action
        super().__init__(
            f"Cannot perform '{attempted_action}' on {entity} "
            f"in state '{current_state}'."
        )