"""
Authentication routes — login and registration.
"""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import authenticate_user, create_access_token, get_current_user, register_user
from app.config import get_settings
from app.models import TokenResponse, UserCreate, UserLogin, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin) -> TokenResponse:
    """Authenticate user and return JWT access token."""
    user = authenticate_user(credentials.email, credentials.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    settings = get_settings()
    token = create_access_token(
        data={
            "sub": user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role.value,
            "college": user.college,
            "department": user.department,
        },
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return TokenResponse(access_token=token, user=user)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate) -> TokenResponse:
    """Register a new student account."""
    user = register_user(data)
    settings = get_settings()
    token = create_access_token(
        data={
            "sub": user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role.value,
            "college": user.college,
            "department": user.department,
        },
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return TokenResponse(access_token=token, user=user)


@router.get("/me", response_model=UserResponse)
async def get_me(user: UserResponse = Depends(get_current_user)):
    """Return the currently authenticated user."""
    return user
