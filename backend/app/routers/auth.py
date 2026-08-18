import hashlib
import time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..models import User
from ..schemas import AuthResponse, LoginRequest, SignupRequest, UserSchema

router = APIRouter(prefix="/auth", tags=["Authentication"])


def hash_password(password: str) -> str:
    """SHA-256 hash a plaintext password."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@router.post("/login", response_model=AuthResponse)
async def login(credentials: LoginRequest, session: AsyncSession = Depends(get_session)) -> AuthResponse:
    email_clean = credentials.email.strip().lower()
    user = await session.scalar(select(User).where(User.email.ilike(email_clean)))

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    # Accept either:
    #   1. Seed users whose password_hash is stored as plaintext (e.g. "Admin@12345")
    #   2. Newly signed-up users whose password_hash is a SHA-256 hex string
    provided_hash = hash_password(credentials.password)
    password_matches = (
        user.password_hash == credentials.password      # plaintext match (seed users)
        or user.password_hash == provided_hash          # SHA-256 match (signed-up users)
    )
    if not password_matches:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = f"ddas_token_{user.role.lower()}_{int(time.time())}"
    user_schema = UserSchema(
        id=user.id,
        fullName=user.full_name,
        email=user.email,
        department=user.department,
        role=user.role,
        joinedDate=user.joined_date,
    )
    return AuthResponse(token=token, user=user_schema, message="Authentication successful")


@router.post("/signup", response_model=AuthResponse)
async def signup(user_data: SignupRequest, session: AsyncSession = Depends(get_session)) -> AuthResponse:
    email_clean = user_data.email.strip().lower()

    # Reject empty or clearly invalid names
    if not user_data.fullName or not user_data.fullName.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Full name is required.")

    # Reject duplicate email
    existing = await session.scalar(select(User).where(User.email.ilike(email_clean)))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this institutional email already exists."
        )

    # Hash the password before storing (consistent with login SHA-256 check)
    new_user = User(
        full_name=user_data.fullName.strip(),
        email=email_clean,
        password_hash=hash_password(user_data.password),   # ← FIXED: was storing plaintext
        department=user_data.department or "Computer Science & Engineering",
        role="USER",
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)

    token = f"ddas_token_user_{int(time.time())}"
    user_schema = UserSchema(
        id=new_user.id,
        fullName=new_user.full_name,
        email=new_user.email,
        department=new_user.department,
        role=new_user.role,
        joinedDate=new_user.joined_date,
    )
    return AuthResponse(token=token, user=user_schema, message="Registration successful")
