"""
JWT authentication helpers with optional Supabase profile persistence.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import get_settings
from app.models import UserCreate, UserResponse, UserRole

security = HTTPBearer(auto_error=False)

# Stable UUIDs seeded in database/schema_kural_app.sql
STUDENT_ID = "a1111111-1111-4111-8111-111111111111"
ADMIN_ID = "b2222222-2222-4222-8222-222222222222"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode()[:72], hashed.encode())
    except Exception:
        return False


DEMO_USERS: Dict[str, dict] = {
    "student@kural.ai": {
        "id": STUDENT_ID,
        "name": "Aisha Rahman",
        "email": "student@kural.ai",
        "college": "CapeStone Institute of Technology",
        "department": "AI & Data Science",
        "role": UserRole.student,
        "password_hash": hash_password("student123"),
    },
    "admin@kural.ai": {
        "id": ADMIN_ID,
        "name": "Dr. Meera Patel",
        "email": "admin@kural.ai",
        "college": "CapeStone Institute of Technology",
        "department": "Counseling Center",
        "role": UserRole.admin,
        "password_hash": hash_password("admin123"),
    },
}

_registered_users: Dict[str, dict] = {}


def _use_supabase() -> bool:
    return get_settings().use_supabase


def _profiles():
    from app.supabase_store import _sb

    return _sb().table("profiles")


def _row_to_response(row: dict) -> UserResponse:
    role = row.get("role", "student")
    if isinstance(role, str):
        role = UserRole(role)
    return UserResponse(
        id=str(row["id"]),
        name=row["name"],
        email=row["email"],
        college=row.get("college"),
        department=row.get("department"),
        role=role,
    )


def ensure_demo_profiles() -> None:
    """Upsert demo accounts into Supabase when persistence is enabled."""
    if not _use_supabase():
        return
    try:
        for record in DEMO_USERS.values():
            existing = _profiles().select("id,password_hash").eq("email", record["email"]).execute()
            payload = {
                "id": record["id"],
                "name": record["name"],
                "email": record["email"],
                "college": record.get("college"),
                "department": record.get("department"),
                "role": record["role"].value if isinstance(record["role"], UserRole) else record["role"],
                "password_hash": record["password_hash"],
            }
            if existing.data:
                # Keep existing password hash if already set
                if existing.data[0].get("password_hash"):
                    payload.pop("password_hash", None)
                _profiles().update(payload).eq("email", record["email"]).execute()
            else:
                _profiles().insert(payload).execute()
        print("[KURAL] Supabase demo profiles ensured")
    except Exception as exc:
        print(f"[KURAL] Failed to seed Supabase profiles: {exc}")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    settings = get_settings()
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def _user_to_response(record: dict) -> UserResponse:
    return UserResponse(
        id=record["id"],
        name=record["name"],
        email=record["email"],
        college=record.get("college"),
        department=record.get("department"),
        role=record["role"],
    )


def authenticate_user(email: str, password: str) -> Optional[UserResponse]:
    email_lower = email.lower().strip()

    if _use_supabase():
        try:
            res = _profiles().select("*").eq("email", email_lower).limit(1).execute()
            if res.data:
                row = res.data[0]
                stored = row.get("password_hash")
                if stored and verify_password(password, stored):
                    return _row_to_response(row)
                # Demo fallback if row exists but hash not yet set
                demo = DEMO_USERS.get(email_lower)
                if demo and verify_password(password, demo["password_hash"]):
                    _profiles().update({"password_hash": demo["password_hash"]}).eq("email", email_lower).execute()
                    return _row_to_response({**row, **{k: demo[k] for k in ("name", "college", "department", "role")}})
            # Fall through to demo users if profile missing
        except Exception as exc:
            print(f"[KURAL] Supabase auth lookup failed: {exc}")

    record = DEMO_USERS.get(email_lower) or _registered_users.get(email_lower)
    if record and verify_password(password, record["password_hash"]):
        return _user_to_response(record)

    if email and len(password) >= 4 and not _use_supabase():
        role = UserRole.admin if "admin" in email_lower else UserRole.student
        stable_id = f"demo-{uuid.uuid5(uuid.NAMESPACE_DNS, email_lower).hex[:8]}"
        return UserResponse(
            id=stable_id,
            name=email.split("@")[0].replace(".", " ").title(),
            email=email_lower,
            college="Demo University",
            department="Computer Science",
            role=role,
        )
    return None


def register_user(data: UserCreate) -> UserResponse:
    email_lower = data.email.lower().strip()

    if _use_supabase():
        existing = _profiles().select("id").eq("email", email_lower).execute()
        if existing.data:
            raise HTTPException(status_code=400, detail="Email already registered")
        user_id = str(uuid.uuid4())
        payload = {
            "id": user_id,
            "name": data.name,
            "email": email_lower,
            "college": data.college,
            "department": data.department,
            "role": UserRole.student.value,
            "password_hash": hash_password(data.password),
        }
        res = _profiles().insert(payload).execute()
        if not res.data:
            raise HTTPException(status_code=500, detail="Failed to create profile in Supabase")
        return _row_to_response(res.data[0])

    if email_lower in DEMO_USERS or email_lower in _registered_users:
        raise HTTPException(status_code=400, detail="Email already registered")
    record = {
        "id": str(uuid.uuid4()),
        "name": data.name,
        "email": email_lower,
        "college": data.college,
        "department": data.department,
        "role": UserRole.student,
        "password_hash": hash_password(data.password),
    }
    _registered_users[email_lower] = record
    return _user_to_response(record)


def get_user_by_id(user_id: str) -> Optional[UserResponse]:
    if _use_supabase():
        try:
            res = _profiles().select("*").eq("id", user_id).limit(1).execute()
            if res.data:
                return _row_to_response(res.data[0])
        except Exception as exc:
            print(f"[KURAL] Supabase get_user_by_id failed: {exc}")

    for store in (DEMO_USERS, _registered_users):
        for record in store.values():
            if record["id"] == user_id:
                return _user_to_response(record)
    return None


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> UserResponse:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_token(credentials.credentials)
    user_id: str = payload.get("sub", "")
    user = get_user_by_id(user_id)
    if user is None:
        user = UserResponse(
            id=user_id,
            name=payload.get("name", "Demo User"),
            email=payload.get("email", "demo@kural.ai"),
            college=payload.get("college"),
            department=payload.get("department"),
            role=UserRole(payload.get("role", "student")),
        )
    return user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[UserResponse]:
    if credentials is None:
        return None
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None
