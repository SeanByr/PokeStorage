from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import UserRegister, UserResponse
from app.security import hash_password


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
