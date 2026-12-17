from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Validate registration requests
class UserRegister(BaseModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=15, max_length=128)


# Control which user details are returned to the frontend
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


# Validate login requests
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
