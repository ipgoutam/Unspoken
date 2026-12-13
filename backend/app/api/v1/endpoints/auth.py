from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.database.dependencies import get_db
from app.models.user import User, UserProfile
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserProfileResponse

router = APIRouter()


class UpdateProfileRequest(BaseModel):
    display_name: str | None = None
    avatar_id: str | None = None
    theme: str | None = None
    sound_enabled: bool | None = None


async def get_current_user(
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    res = await db.execute(select(User).options(selectinload(User.profile)).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def _to_profile_response(user: User) -> UserProfileResponse:
    return UserProfileResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        display_name=user.profile.display_name,
        avatar_id=user.profile.avatar_id,
        theme=user.profile.theme,
        sound_enabled=user.profile.sound_enabled,
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(
        select(User).where((User.username == payload.username) | (User.email == payload.email))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username or email already registered")

    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    user.profile = UserProfile(display_name=payload.display_name or payload.username)
    db.add(user)
    await db.commit()
    await db.refresh(user, ["profile"])

    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user=_to_profile_response(user))


@router.get("/me", response_model=UserProfileResponse)
async def get_me(user: User = Depends(get_current_user)):
    return _to_profile_response(user)


@router.patch("/profile", response_model=UserProfileResponse)
async def update_profile(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if payload.display_name is not None:
        user.profile.display_name = payload.display_name.strip()
    if payload.avatar_id is not None:
        user.profile.avatar_id = payload.avatar_id
    if payload.theme is not None:
        user.profile.theme = payload.theme
    if payload.sound_enabled is not None:
        user.profile.sound_enabled = payload.sound_enabled
    await db.commit()
    await db.refresh(user, ["profile"])
    return _to_profile_response(user)


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).options(selectinload(User.profile)).where(User.username == payload.username)
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token(user.id)
    return AuthResponse(access_token=token, user=_to_profile_response(user))


@router.get("/me", response_model=UserProfileResponse)
async def get_me(user: User = Depends(get_current_user)):
    return _to_profile_response(user)


@router.patch("/profile", response_model=UserProfileResponse)
async def update_profile(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if payload.display_name is not None:
        user.profile.display_name = payload.display_name.strip()
    if payload.avatar_id is not None:
        user.profile.avatar_id = payload.avatar_id
    if payload.theme is not None:
        user.profile.theme = payload.theme
    if payload.sound_enabled is not None:
        user.profile.sound_enabled = payload.sound_enabled
    await db.commit()
    await db.refresh(user, ["profile"])
    return _to_profile_response(user)
