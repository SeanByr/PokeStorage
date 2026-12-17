from datetime import datetime, timezone

from fastapi import Cookie, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, UserSession
from app.security import hash_session_token


# Retrieve the user associated with a valid session
def get_current_user(
    session_token: str | None = Cookie(default=None), db: Session = Depends(get_db)
) -> User:

    if not session_token:
        raise HTTPException(status_code=401, detail="Authentication required")

    session = db.get(UserSession, hash_session_token(session_token))

    # Reject missing or expired sessions
    if not session or session.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    user = db.get(User, session.user_id)

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
