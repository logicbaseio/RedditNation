"""Auth: register, login, JWT."""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import DbSession, CurrentUser
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.schemas.auth import Token, UserCreate, UserLogin, UserResponse
from app.config import get_settings

router = APIRouter()
settings = get_settings()


@router.post("/register", response_model=UserResponse)
def register(payload: UserCreate, db: DbSession):
    """Register a new user."""
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: DbSession):
    """Login and return JWT."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )
    access_token = create_access_token(subject=user.id, email=user.email)
    expires_in = settings.access_token_expire_minutes * 60
    return Token(access_token=access_token, token_type="bearer", expires_in=expires_in)


@router.get("/me", response_model=UserResponse)
def me(current_user: CurrentUser):
    """Return current user."""
    return current_user
