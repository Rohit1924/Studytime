"""Simple one-step registration and login endpoints (no heavy verification)."""

import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import create_auth_token, get_optional_user, hash_password, verify_password
from database import get_db
from models import User
from schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["auth"])

_USERNAME_RE = re.compile(r"^[a-z0-9_.-]+$")


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
    }


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    clean_username = data.username.strip().lower()
    if not _USERNAME_RE.match(clean_username):
        raise HTTPException(
            status_code=400,
            detail="Username may only contain letters, numbers, dots, dashes, or underscores.",
        )

    existing = db.query(User).filter(User.username == clean_username).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This username is already taken. Please sign in or pick another one.",
        )

    user = User(
        username=clean_username,
        display_name=data.display_name.strip(),
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_auth_token(user.id, user.username)
    return {
        "message": "Account created successfully!",
        "token": token,
        "user": _serialize_user(user),
    }


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    clean_username = data.username.strip().lower()
    user = db.query(User).filter(User.username == clean_username).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    token = create_auth_token(user.id, user.username)
    return {
        "message": "Welcome back!",
        "token": token,
        "user": _serialize_user(user),
    }


@router.get("/me")
def me(current_user: User | None = Depends(get_optional_user)):
    if not current_user:
        return {"authenticated": False, "user": None}
    return {"authenticated": True, "user": _serialize_user(current_user)}
