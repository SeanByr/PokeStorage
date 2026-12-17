import os

from datetime import datetime, timedelta, timezone

from fastapi import Depends, APIRouter, HTTPException, Response, status
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, UserSession
from app.schemas import UserRegister, UserResponse, UserLogin
from app.security import (
    hash_password,
    verify_password,
    generate_session_token,
    hash_session_token,
    DUMMY_HASH,
)


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(user: UserRegister, db: Session = Depends(get_db)):
    # Normalise email addresses before storing them
    email = user.email.lower()

    # Insert the user unless the email already exists
    statement = (
        insert(User)
        .values(email=email, password_hash=hash_password(user.password))
        .on_conflict_do_nothing(index_elements=["email"])
        .returning(User)
    )

    new_user = db.execute(statement).scalar_one_or_none()

    if new_user is None:
        raise HTTPException(status_code=409, detail="Email already registered")

    db.commit()

    return new_user


# Sessions remain valid for 24 hours
SESSION_DURATION = 86400


@router.post("/login", response_model=UserResponse)
def login(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    # Retrieve the account associated with the email
    user = db.query(User).filter_by(email=credentials.email.lower()).first()

    password_hash = user.password_hash if user else DUMMY_HASH

    # Return the same error for incorrect credentials
    if not verify_password(credentials.password, password_hash) or not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = generate_session_token()

    # Store the session with an expiration time
    session = UserSession(
        token_hash=hash_session_token(token),
        user_id=user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=SESSION_DURATION),
    )

    db.add(session)
    db.commit()

    # Store the session token within an HTTP-only cookie
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=os.getenv("COOKIE_SECURE", "true").lower() == "true",
        samesite="lax",
        max_age=SESSION_DURATION,
    )

    return user
