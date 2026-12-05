from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AuditLog, AuthToken, User
from app.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserResponse,
    VerifyEmailRequest,
)
from app.security import (
    COOKIE_NAME,
    check_rate_limit,
    create_access_token,
    generate_raw_token,
    get_current_user,
    hash_password,
    hash_token,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _log_audit(db: Session, user_id: int | None, action: str, details: str = "") -> None:
    db.add(AuditLog(user_id=user_id, action=action, details=details))
    db.commit()


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    check_rate_limit(f"register:{request.client.host if request.client else 'unknown'}", max_requests=10, window_seconds=60)
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered.")

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role="researcher",  # Always researcher; never allow self-assigned admin
        email_verified=False,
        account_status="active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    raw_token = generate_raw_token()
    db.add(
        AuthToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            token_type="email_verify",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
    )
    db.commit()
    _log_audit(db, user.id, "user_registered", f"Registered {email}")

    return {
        "message": "Registration successful. Please verify your email.",
        "user": UserResponse.model_validate(user),
        "verification_token": raw_token,
        "verification_url": f"{settings.FRONTEND_URL}/verify-email?token={raw_token}",
    }


@router.post("/verify-email", response_model=dict)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    token_rec = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == hash_token(payload.token),
            AuthToken.token_type == "email_verify",
            AuthToken.used == False,  # noqa: E712
        )
        .first()
    )
    if not token_rec:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or already used verification token.")
    if token_rec.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification token has expired.")

    user = db.query(User).filter(User.id == token_rec.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.email_verified = True
    token_rec.used = True
    db.commit()
    _log_audit(db, user.id, "email_verified", f"Email verified for {user.email}")
    return {"message": "Email verified successfully."}


@router.post("/login", response_model=dict)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    check_rate_limit(f"login:{request.client.host if request.client else 'unknown'}", max_requests=15, window_seconds=60)
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    if user.account_status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated.")

    token = create_access_token(user.id, user.role)
    is_https = settings.BACKEND_URL.startswith("https://")
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="none" if is_https else "lax",
        secure=is_https,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    _log_audit(db, user.id, "user_login", f"Login from {user.email}")
    return {
        "message": "Login successful.",
        "access_token": token,
        "user": UserResponse.model_validate(user),
    }


@router.post("/logout", response_model=dict)
def logout(response: Response):
    response.delete_cookie(key=COOKIE_NAME)
    return {"message": "Logged out successfully."}


@router.post("/forgot-password", response_model=dict)
def forgot_password(payload: ForgotPasswordRequest, request: Request, db: Session = Depends(get_db)):
    check_rate_limit(f"forgot:{request.client.host if request.client else 'unknown'}", max_requests=10, window_seconds=60)
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {"message": "If an account with that email exists, a password reset link has been generated."}

    raw_token = generate_raw_token()
    db.add(
        AuthToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            token_type="password_reset",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        )
    )
    db.commit()
    _log_audit(db, user.id, "password_reset_requested", f"Reset requested for {email}")
    return {
        "message": "If an account with that email exists, a password reset link has been generated.",
        "reset_token": raw_token,
        "reset_url": f"{settings.FRONTEND_URL}/reset-password?token={raw_token}",
    }


@router.post("/reset-password", response_model=dict)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_rec = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == hash_token(payload.token),
            AuthToken.token_type == "password_reset",
            AuthToken.used == False,  # noqa: E712
        )
        .first()
    )
    if not token_rec:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or already used reset token.")
    if token_rec.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token has expired.")

    user = db.query(User).filter(User.id == token_rec.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.password_hash = hash_password(payload.new_password)
    token_rec.used = True
    db.commit()
    _log_audit(db, user.id, "password_reset_completed", f"Password reset for {user.email}")
    return {"message": "Password has been reset successfully."}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    current_user.name = payload.name.strip()
    db.commit()
    db.refresh(current_user)
    _log_audit(db, current_user.id, "profile_updated", "Updated display name")
    return current_user
