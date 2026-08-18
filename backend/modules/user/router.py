"""
user/router.py

HTTP routing layer for the user module.
Receives requests, calls logic.py, returns responses.
No business logic here — only HTTP handling and exception mapping.
"""

from fastapi import APIRouter, Header
from typing import Optional

from modules.user import logic
from modules.user.models import UserCreate, UserUpdate, LoginRequest
from shared.exceptions import NotFoundError, ConflictError, ValidationError, ForbiddenError
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post("", status_code=201)
def create_user(body: UserCreate):
    """
    POST /users
    Creates a new user account.
    Returns 201 on success, 409 if email already in use, 400 if role is invalid.
    """
    try:
        return logic.create_user(body.model_dump())
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message})


@router.get("/{user_id}")
def get_user(user_id: int):
    """
    GET /{user_id}
    Returns a user by id.
    """
    try:
        return logic.get_user(user_id)
    except NotFoundError:
        return JSONResponse(status_code=404, content={"error": "User not found."})


@router.put("/{user_id}")
def update_user(user_id: int, body: UserUpdate,
                x_user_role: Optional[str] = Header(None)):
    """
    PUT /{user_id}
    Updates a user account. Admin only.
    """
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Admin access required."})
    try:
        return logic.update_user(user_id, body.model_dump(exclude_none=True))
    except NotFoundError:
        return JSONResponse(status_code=404, content={"error": "User not found."})
    except ConflictError as e:
        return JSONResponse(status_code=409, content={"error": e.message})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})


@router.delete("/{user_id}")
def deactivate_user(user_id: int,
                    x_user_role: Optional[str] = Header(None)):
    """
    DELETE /{user_id}
    Deactivates a user account. Admin only.
    """
    if x_user_role != "admin":
        return JSONResponse(status_code=403, content={"error": "Admin access required."})
    try:
        logic.deactivate_user(user_id)
        return {"message": "User deactivated."}
    except NotFoundError:
        return JSONResponse(status_code=404, content={"error": "User not found."})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message, "reason": e.reason})


@router.post("/auth/login")
def login(body: LoginRequest):
    """
    POST /auth/login
    Simulates login by finding a user by email.
    """
    try:
        return logic.login(body.email)
    except NotFoundError:
        return JSONResponse(
            status_code=404,
            content={"error": f"No account found with email {body.email}."}
        )
    except ForbiddenError as e:
        return JSONResponse(status_code=403, content={"error": e.message})


@router.get("/{user_id}/progress")
def get_progress(user_id: int,
                 x_user_role: Optional[str] = Header(None)):
    """
    GET /{user_id}/progress
    Returns a student's academic progress. Student or admin only.
    """
    if x_user_role not in ("student", "admin"):
        return JSONResponse(status_code=403, content={"error": "Access denied."})
    try:
        return logic.get_progress(user_id)
    except NotFoundError:
        return JSONResponse(status_code=404, content={"error": "User not found."})
    except ValidationError as e:
        return JSONResponse(status_code=400, content={"error": e.message})
    